"""EduFlex MCP server (Phase 3, D26): the path tools over stdio, read-only.

An MCP client (Claude Code, Claude Desktop) starts it through
scripts/mcp_server.py, which loads backend/.env first (importing `src` reads the
configuration, so .env cannot be loaded from here):
    cd backend && .venv/Scripts/python -m scripts.mcp_server    (Windows)
    cd backend && .venv/bin/python -m scripts.mcp_server        (Linux, macOS)
It uses the same database and LLM as the app. stdout carries the MCP protocol,
so logs go to stderr only.

Tools wrap src/agent/tools/path_tools.py (D25), so they give the same answers
as /generate and the eval. None of them writes to the database. Inputs are
bounded (text length, list sizes) before any model or database call.
"""
import logging
import sys
from contextlib import contextmanager
from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import BaseModel, Field

from src.agent.course_levels import RANK
from src.agent.tools import path_tools as pt

MAX_DESCRIPTION_CHARS = 5000
MAX_SKILLS = 50
MAX_SKILL_CHARS = 200  # the course skill columns are String(200)
MAX_RESULTS = 50

Skill = Annotated[str, Field(min_length=1, max_length=MAX_SKILL_CHARS)]
Skills = Annotated[list[Skill], Field(max_length=MAX_SKILLS)]
Level = Literal["beginner", "intermediate", "advanced"]
Description = Annotated[str, Field(min_length=1, max_length=MAX_DESCRIPTION_CHARS)]
LEVEL_NAMES = {rank: name for name, rank in RANK.items()}

READ_ONLY = ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True,
                            open_world_hint=False)


class CourseSummary(BaseModel):
    id: int
    title: str
    course_code: str | None = None
    credits: str | None = None
    level: str | None = None  # from course_level; None if unlabelled
    skills_gained: list[str] = Field(default_factory=list)
    prerequisite_skills: list[list[str]] = Field(default_factory=list)
    url: str | None = None


class CourseSearch(BaseModel):
    courses: list[CourseSummary]
    total: int  # courses in the catalog before `limit`


class PathStep(BaseModel):
    title: str
    aim: str | None = None
    skills_gained: list[str] = Field(default_factory=list)
    covered_skills: list[str] = Field(default_factory=list)
    credits: str | None = None
    url: str | None = None
    # prerequisite items no catalogue course teaches, assumed as background (D33)
    assumed_background: list[str] = Field(default_factory=list)
    # title of the later course this bridge step is in the path to unlock; None for other steps
    unlocks: str | None = None


class LearningPath(BaseModel):
    steps: list[PathStep]
    skills_covered: list[str]
    skills_missing: list[str]


class CoursePrerequisites(pt.PrerequisiteCheck):
    course_id: int
    title: str


_app = None


@contextmanager
def app_context():
    """The Flask app context for database access, app created on first use
    (so the client's handshake does not wait for the embedding model)."""
    global _app
    if _app is None:
        from src import create_app
        _app = create_app()
    with _app.app_context():
        yield


def catalog():
    """The app's courses as an anonymous requester sees them: public courses only (F22)."""
    return pt.DatabaseCatalog()


def summary(course, ranks):
    return CourseSummary(
        id=course["id"], title=course.get("title") or "", course_code=course.get("course_code"),
        credits=course.get("credits"), level=LEVEL_NAMES.get(ranks.get(str(course["id"]))),
        skills_gained=course.get("skills_gained") or [],
        prerequisite_skills=course.get("prerequisite_skills") or [], url=course.get("url"))


server = MCPServer(
    name="eduflex",
    instructions=(
        "EduFlex course and learning-path tools over the course catalog. Typical use: "
        "extract_profile on a learner's own description, then build_path with its skills and level; "
        "search_courses and check_prerequisites to explore single courses. Read-only."),
)


@server.tool(annotations=ToolAnnotations(read_only_hint=True, destructive_hint=False,
                                         idempotent_hint=False, open_world_hint=True))
def extract_profile(description: Annotated[str, Field(min_length=1, max_length=MAX_DESCRIPTION_CHARS)]) -> pt.Profile:
    """Learner profile from a free-text description: current and target skills (normalized) and the
    starting level. Sends the text to the configured LLM (the same model as the app)."""
    from src.agent.llm_client import get_llm_client
    with app_context():
        profile = pt.extract_profile(description, get_llm_client())
    if profile is None:
        raise ToolError("The model gave no valid profile for this description; try rephrasing it.")
    return profile


@server.tool(annotations=READ_ONLY)
def search_courses(target_skills: Annotated[Skills, Field(min_length=1)], learner_level: Level | None = None,
                   limit: Annotated[int, Field(ge=1, le=MAX_RESULTS)] = 10,
                   description: Description | None = None) -> CourseSearch:
    """Courses nearest to the target skills first, as /generate offers them to the path builder.
    With description (the learner's own words), it joins the query as in /generate. With
    learner_level, courses two levels away (advanced for a beginner, beginner for an advanced
    learner) move to the end."""
    with app_context():
        cat = catalog()
        courses = pt.search_courses(target_skills, learner_level, cat, learner_text=description)
        ranks = cat.course_ranks()
    return CourseSearch(courses=[summary(c, ranks) for c in courses[:limit]], total=len(courses))


@server.tool(annotations=READ_ONLY)
def check_prerequisites(course_id: int, known_skills: Skills) -> CoursePrerequisites:
    """Whether a learner with known_skills may take a course: per prerequisite group, whether it is
    met and which items are not. A course is open when any group is met. Items naming a course
    count only when that course title or code is in known_skills."""
    with app_context():
        courses = catalog().ordered([])
    course = next((c for c in courses if c.get("id") == course_id), None)
    if course is None:
        raise ToolError(f"No course with id {course_id}.")
    check = pt.check_prerequisites(course, known_skills, [c.get("title") or "" for c in courses])
    return CoursePrerequisites(course_id=course_id, title=course.get("title") or "", **check.model_dump())


@server.tool(annotations=READ_ONLY)
def build_path(current_skills: Skills, target_skills: Annotated[Skills, Field(min_length=1)],
               learner_level: Level | None = None, description: Description | None = None) -> LearningPath:
    """A learning path from the current to the target skills, built as /generate builds it (vector
    order, difficulty demote, prerequisite chaining). Pass the learner's description to order courses
    exactly as /generate does. Lists the target skills no course covers. Empty, with every target
    skill missing, when the request lies outside the catalogue (as /generate)."""
    with app_context():
        cat = catalog()
        courses = pt.search_courses(target_skills, learner_level, cat, learner_text=description)
        fit = pt.catalogue_fit(target_skills, courses, cat, description)
        path = pt.build_path(current_skills, target_skills, courses, fit=fit)
    steps = [PathStep(title=t["title"], aim=t.get("aim"), skills_gained=t.get("skills_gained") or [],
                      covered_skills=t.get("covered_skills") or [], credits=t.get("credits"), url=t.get("uri"),
                      assumed_background=t.get("assumed_background") or [], unlocks=t.get("unlocks"))
             for t in path.trajectory]
    return LearningPath(steps=steps, skills_covered=path.skills_covered, skills_missing=path.skills_missing)


def main():
    logging.basicConfig(stream=sys.stderr, level=logging.WARNING, force=True)
    server.run("stdio")
