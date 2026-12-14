"""Path tools (Phase 3, D25): the steps of /generate as typed functions.

extract_profile -> search_courses -> build_path is the fixed workflow of
/generate; check_prerequisites answers one course on its own. The route, the
eval runner (eval/run_eval.py, rescore_paths, replay_paths) and later the MCP
server (D26) call these functions, so the eval measures the production code.

Courses come from a CourseCatalog: DatabaseCatalog for the app (pgvector order,
course_level table), the snapshot catalog in eval/run_eval.py for the eval.
Each tool keeps the trace span the route had (`skills.normalize`,
`courses.load`, `courses.levels`, `path.build`).
"""
import numpy as np
from pydantic import BaseModel, Field

from src.agent.course_levels import RANK, level_filter
from src.agent.embeddings import encode
from src.agent.tools.profile_pipeline import ProfilePipeline
from src.agent.tools.skill_normalizer import SkillNormalizer
from src.agent.tools.trajectory_builder import (build_trajectory, clean_for_embedding,
                                                prereq_satisfied_check)
from src.config import Config
from src.tracing import get_tracer, set_attrs

BUILDERS = {  # builder name -> build_trajectory options (`--builder` in the eval)
    "first-fit": {"chain_prereqs": False},
    "chain": {"chain_prereqs": True},
    "max-cover": {"chain_prereqs": False, "pick": "max-cover"},
    "chain-max-cover": {"chain_prereqs": True, "pick": "max-cover"},
    # F23 experiments (eval only): a stricter skill-coverage threshold (default 0.65)
    "chain-cov70": {"chain_prereqs": True, "coverage_threshold": 0.70},
    "chain-cov75": {"chain_prereqs": True, "coverage_threshold": 0.75},
    "chain-cov80": {"chain_prereqs": True, "coverage_threshold": 0.80},
    # Default since baseline-v13 (D33): prerequisite items no offered course teaches do not block
    "chain-soft": {"chain_prereqs": True, "soft_untaught": True},
}
LEVEL_MODES = ("off", "demote", "drop")
# Path status for the learner (Phase 3 step 3c): why a path is empty
PATH_STATUSES = ("ok", "no_learning_goal", "no_matching_courses", "no_change")
# Question back to the learner when no learning goal was found (Phase 3 step
# 3d, D28): the only low-confidence case with a measured, reliable signal.
CLARIFICATION_QUESTION = (
    "Which job or skills would you like to reach? For example: "
    "'I am a land surveyor and want to become a GIS analyst.'")
# A follow-up in a conversation that asks for no change (greeting, thanks, a question
# about the tool, an instruction to the system; D45): no new path, and this hint instead.
NO_CHANGE_HINT = (
    "Tell me what to change, for example 'only the radar part', "
    "'leave out programming' or 'I already know Python'.")
PREREQ_THRESHOLD = 0.75  # build_trajectory's default `threshold`
# Catalogue fit (F24): a request is outside the catalogue when fewer than
# FIT_MIN_SKILL_SHARE of its target skills are taught by some course (a course
# skill at FIT_SKILL_THRESHOLD or more) and the nearest course is less similar
# to the request than FIT_MIN_SIMILARITY. Chosen on saved runs (evaluation.md,
# F24): every out-of-catalogue path caught for any share cut-off in 0.21-0.35
# and similarity cut-off in 0.47-0.53; these are the middle of that range.
CATALOGUE_FIT_MODES = ("on", "off")
FIT_SKILL_THRESHOLD = PREREQ_THRESHOLD
FIT_MIN_SKILL_SHARE = 0.25
FIT_MIN_SIMILARITY = 0.50


class Profile(BaseModel):
    """A learner profile with normalized skills (extract_profile)."""
    title: str = ""
    description: str = ""
    level: str | None = None  # beginner | intermediate | advanced, or None if unknown
    current_skills: list[str] = Field(default_factory=list)
    target_skills: list[str] = Field(default_factory=list)


class PathResult(BaseModel):
    """A learning path (build_path). trajectory items are the builder's course dicts."""
    trajectory: list[dict]
    skills_covered: list[str]
    skills_missing: list[str]


class CatalogueFit(BaseModel):
    """How well the catalogue fits a request (catalogue_fit, F24). None: not measurable."""
    skill_share: float | None = None
    best_similarity: float | None = None
    outside: bool = False


class GroupCheck(BaseModel):
    items: list[str]
    met: bool
    unmet: list[str]


class PrerequisiteCheck(BaseModel):
    """Whether a course is open to a learner (check_prerequisites)."""
    unlocked: bool
    groups: list[GroupCheck]


class CourseCatalog:
    """Where courses come from. `order` names the course order for traces."""
    order = "created"

    def ordered(self, target_skills: list[str], learner_text: str | None = None) -> list[dict]:
        """All courses as dicts, nearest to the query (target skills, and the
        learner's own text when the catalog's query uses it) first."""
        raise NotImplementedError

    def course_ranks(self) -> dict[str, int]:
        """course id (str) -> level rank (0-2) for the labelled courses."""
        raise NotImplementedError

    def best_similarity(self, target_skills: list[str], learner_text: str | None = None) -> float | None:
        """Cosine similarity of the query to the nearest course, or None if unknown."""
        return None


class DatabaseCatalog(CourseCatalog):
    """The app's courses: pgvector order (COURSE_ORDER, COURSE_QUERY) and the course_level table.

    Only public courses, plus user_id's own private ones when given (F22).
    """

    def __init__(self, order=None, query=None, user_id=None):
        self.order = order or Config.COURSE_ORDER
        self.query = query or Config.COURSE_QUERY
        self.user_id = user_id

    def ordered(self, target_skills, learner_text=None):
        if self.order == "vector":
            from src.agent.course_vectors import ordered_courses_sql
            return ordered_courses_sql(target_skills, learner_text, self.query, self.user_id)
        from src.agent.course_vectors import visible_courses
        from src.models import Course
        return [c.to_dict() for c in Course.query.filter(visible_courses(self.user_id))
                .order_by(Course.created_at.asc()).all()]

    def course_ranks(self):
        from src.agent.course_levels import stored_course_ranks
        return stored_course_ranks()

    def best_similarity(self, target_skills, learner_text=None):
        from src.agent.course_vectors import best_similarity_sql
        return best_similarity_sql(target_skills, learner_text, self.query, self.user_id)


def extract_profile(description: str, llm, normalizer=None, pipeline=None,
                    earlier: list[str] | None = None) -> Profile | None:
    """Learner profile from free text: the LLM extraction, then skill normalization.

    None when the LLM gives no valid profile. `normalizer` is reset first (fresh
    per request, its embedding cache kept); `pipeline` lets the caller read
    last_errors (the eval). `earlier`: the learner's earlier messages in the
    session, oldest first; they go into the prompt with the description (D42).
    """
    pipeline = pipeline or ProfilePipeline(llm)
    raw = pipeline.run(description, earlier) if earlier else pipeline.run(description)
    if not raw:
        return None
    if normalizer is None:
        normalizer = SkillNormalizer()
    else:
        normalizer.known_skills, normalizer.embeddings = [], []
    with get_tracer().start_as_current_span("skills.normalize") as step:
        current = normalizer.normalize_list(raw["current_profile"]["skills"])
        future = normalizer.normalize_list(raw["future_profile"]["skills"])
        set_attrs(step, **{"eduflex.current_skills": len(current),
                           "eduflex.target_skills": len(future)})
    return Profile(title=raw.get("title") or "", description=raw.get("description") or "",
                   level=raw.get("level"), current_skills=current, target_skills=future)


def search_courses(target_skills: list[str], learner_level: str | None, catalog: CourseCatalog,
                   levels: str | None = None, rerank: bool = False,
                   learner_text: str | None = None) -> list[dict]:
    """Courses in the order the builder should try them.

    Nearest to the target skills first (catalog order; with learner_text, the
    learner's own description joins the query when the catalog's query is
    "mean", F23); with rerank, the top is
    reordered by the cross-encoder (eval only, D23); with levels "demote"
    (default COURSE_LEVELS) or "drop", courses two levels from the learner are
    moved to the end or removed (D22).
    """
    levels = levels or Config.COURSE_LEVELS
    if levels not in LEVEL_MODES:
        raise ValueError(f"levels must be one of {LEVEL_MODES}, not {levels!r}")
    tracer = get_tracer()
    with tracer.start_as_current_span("courses.load") as step:
        courses = catalog.ordered(target_skills, learner_text)
        set_attrs(step, **{"eduflex.courses": len(courses), "eduflex.course_order": catalog.order,
                           "eduflex.course_query": getattr(catalog, "query", "skills"),
                           "eduflex.learner_text": bool(learner_text)})
    if rerank:
        from src.agent.course_rerank import rerank as cross_encoder_rerank
        courses = cross_encoder_rerank(courses, target_skills)
    if levels != "off":
        with tracer.start_as_current_span("courses.levels") as step:
            courses = level_filter(courses, RANK.get(learner_level), catalog.course_ranks(), levels)
            set_attrs(step, **{"eduflex.learner_level": learner_level or "unknown"})
    return courses


def catalogue_fit(target_skills: list[str], courses: list[dict], catalog: CourseCatalog,
                  learner_text: str | None = None, mode: str | None = None) -> CatalogueFit:
    """Whether the request lies outside the catalogue (F24).

    skill_share: the share of target skills that some offered course teaches (a
    course skill at FIT_SKILL_THRESHOLD or more); best_similarity: the catalog's
    nearest course to the query (the same query as the course order). outside
    when both are below their cut-offs and mode is "on" (default CATALOGUE_FIT).
    One weak skill match (e.g. 'Tax Auditing' -> a geospatial auditing course)
    then no longer builds a path for a topic the catalogue does not teach.
    """
    mode = mode or Config.CATALOGUE_FIT
    if mode not in CATALOGUE_FIT_MODES:
        raise ValueError(f"mode must be one of {CATALOGUE_FIT_MODES}, not {mode!r}")
    fit = CatalogueFit()
    if mode == "off":
        return fit
    with get_tracer().start_as_current_span("path.fit") as step:
        targets = [clean_for_embedding(s) for s in target_skills if s and s.strip()]
        rows = [encode(c["skills_gained"]) for c in courses if c.get("skills_gained")]
        if targets and rows:
            taught = _unit(np.vstack(rows))
            best = (_unit(encode(targets, cache=False)) @ taught.T).max(axis=1)
            fit.skill_share = float((best >= FIT_SKILL_THRESHOLD).mean())
        fit.best_similarity = catalog.best_similarity(target_skills, learner_text)
        fit.outside = (fit.skill_share is not None and fit.best_similarity is not None
                       and fit.skill_share < FIT_MIN_SKILL_SHARE
                       and fit.best_similarity < FIT_MIN_SIMILARITY)
        set_attrs(step, **{"eduflex.fit_skill_share": fit.skill_share,
                           "eduflex.fit_best_similarity": fit.best_similarity,
                           "eduflex.outside_catalogue": fit.outside})
    return fit


def _unit(rows):
    rows = np.asarray(rows, dtype=np.float32)
    return rows / np.maximum(np.linalg.norm(rows, axis=1, keepdims=True), 1e-12)


def build_path(current_skills: list[str], target_skills: list[str], courses: list[dict],
               builder: str = "chain-soft", fit: CatalogueFit | None = None) -> PathResult:
    """A path from the current to the target skills, trying courses in the given order.

    The courses are copied first: the builder adds an embedding to each one.
    With a fit that is outside the catalogue (catalogue_fit), the path is empty
    and every target skill is missing.
    """
    if fit is not None and fit.outside:
        return PathResult(trajectory=[], skills_covered=[], skills_missing=list(target_skills))
    with get_tracer().start_as_current_span("path.build") as step:
        trajectory, insight = build_trajectory(current_skills, target_skills,
                                               [dict(c) for c in courses], **BUILDERS[builder])
        result = PathResult(trajectory=trajectory, skills_covered=insight["skills_covered"],
                            skills_missing=insight.get("skills_missing", []))
        set_attrs(step, **{"eduflex.path_length": len(result.trajectory),
                           "eduflex.skills_covered": len(result.skills_covered),
                           "eduflex.skills_missing": len(result.skills_missing)})
    return result


def apply_corrections(current_skills: list[str], courses: list[dict], known_skills=(),
                      excluded_courses=(), completed_courses=()) -> tuple[list[str], list[dict]]:
    """The learner's corrections to a path (D37): (current skills, courses to try).

    known_skills count as already had. completed_courses are left out and the
    skills they teach count as had; those skills come from the catalogue rows,
    not from the request. excluded_courses are left out. Course titles match
    exactly, as the path's steps carry them.
    """
    completed = set(completed_courses)
    left_out = completed | set(excluded_courses)
    current = list(current_skills)
    for skill in [*known_skills, *(s for c in courses if c.get("title") in completed
                                  for s in c.get("skills_gained") or [])]:
        if skill and skill not in current:
            current.append(skill)
    return current, [c for c in courses if c.get("title") not in left_out]


def path_status(profile: Profile, path: PathResult) -> str:
    """Why the path looks the way it does (PATH_STATUSES).

    no_learning_goal: the profile has no target skills (off-topic or too vague
    text); no_matching_courses: target skills but no course on the path; ok:
    a non-empty path. On baseline-v9 this gives no_learning_goal for all 15
    off-topic runs and 5 of 20 vague runs, no_matching_courses for exactly the
    10 out-of-catalogue runs, ok for all others.
    """
    if not profile.target_skills:
        return "no_learning_goal"
    if not path.trajectory:
        return "no_matching_courses"
    return "ok"


def clarification(status: str) -> str | None:
    """The question or hint for the learner for a path status, or None."""
    if status == "no_learning_goal":
        return CLARIFICATION_QUESTION
    return NO_CHANGE_HINT if status == "no_change" else None


def conversation_status(status: str, follow_up: bool) -> str:
    """In a conversation (D45), a follow-up without a learning goal asks for no change:
    no_change instead of no_learning_goal. Other statuses, and first messages, stay."""
    return "no_change" if follow_up and status == "no_learning_goal" else status


def conversation_text(description: str, earlier: list[str] | None = None) -> str:
    """The learner's text for course search and the catalogue fit (F23, F24): in a
    conversation the earlier messages and the latest one (D45), so a message such as
    "hello" or "in three months" does not pull the course order; else the description."""
    return "\n".join([*(earlier or []), description])


def check_prerequisites(course: dict, known_skills: list[str], course_titles=(),
                        threshold: float = PREREQ_THRESHOLD) -> PrerequisiteCheck:
    """Which prerequisite groups of a course the learner meets.

    The builder's rule: a course is unlocked when it has no prerequisite groups
    or any non-empty group is met; a group is met when every item is. An item
    naming a course (a course code, or a title in `course_titles`) must be in
    `known_skills` exactly; any other item needs a known skill with embedding
    similarity >= threshold.
    """
    raw = course.get("prerequisite_skills") or []
    titles = {t.lower() for t in course_titles}
    known = list(known_skills)
    known_emb = encode(known, cache=False) if known else None
    groups = []
    for group in raw:
        if not group:
            continue
        unmet = [item for item in group if not _item_met(item, known, known_emb, threshold, titles)]
        groups.append(GroupCheck(items=list(group), met=not unmet, unmet=unmet))
    return PrerequisiteCheck(unlocked=not raw or any(g.met for g in groups), groups=groups)


def _item_met(item, known, known_emb, threshold, titles):
    if not item:
        return True
    if known_emb is None:  # no known skills: only a course reference could be met, and it is not
        return False
    return prereq_satisfied_check([item], known, known_emb, threshold, titles)
