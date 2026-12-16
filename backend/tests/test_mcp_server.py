"""Tests for the MCP server (src/mcp_server.py, D26), in-process through the SDK client.
Fake catalog and LLM; no database, no network; the embedding model for check_prerequisites."""
import importlib.util
import unittest
from contextlib import nullcontext
from unittest.mock import patch

from src.agent.tools import path_tools as pt

HAVE_MCP = importlib.util.find_spec("mcp") is not None  # requirements-mcp.txt, not in the Docker image
if HAVE_MCP:
    from mcp import Client

    from src import mcp_server as ms

COURSES = [
    {"id": 1, "title": "Advanced SAR", "course_code": "201", "credits": "5",
     "skills_gained": ["SAR interferometry"], "prerequisite_skills": [["Remote Sensing"]], "url": "u1"},
    {"id": 2, "title": "Intro to GIS", "course_code": "202", "credits": "5",
     "skills_gained": ["GIS"], "prerequisite_skills": [], "url": "u2"},
    {"id": 3, "title": "Python for GIS", "course_code": None, "credits": "",
     "skills_gained": ["Python"], "prerequisite_skills": [["Intro to GIS"], ["Python programming"]]},
]
RANKS = {"1": 2, "2": 0}


class FakeCatalog(pt.CourseCatalog):
    order = "fake"

    def ordered(self, target_skills, learner_text=None):
        return [dict(c) for c in COURSES]

    def course_ranks(self):
        return RANKS


@unittest.skipUnless(HAVE_MCP, "mcp SDK not installed (pip install -r requirements-mcp.txt)")
class McpServerTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        for target, value in (("app_context", nullcontext), ("catalog", FakeCatalog)):
            p = patch.object(ms, target, value)
            p.start()
            self.addCleanup(p.stop)

    async def call(self, name, arguments):
        async with Client(ms.server) as client:
            return await client.call_tool(name, arguments)

    async def test_lists_the_four_tools_read_only(self):
        async with Client(ms.server) as client:
            tools = {t.name: t for t in (await client.list_tools()).tools}
        self.assertEqual(set(tools), {"extract_profile", "search_courses", "check_prerequisites", "build_path"})
        self.assertTrue(all(t.annotations.read_only_hint for t in tools.values()))
        self.assertTrue(tools["extract_profile"].annotations.open_world_hint)  # calls the LLM

    async def test_search_courses_demotes_and_limits(self):
        with patch.object(pt.Config, "COURSE_LEVELS", "demote"):
            result = await self.call("search_courses", {"target_skills": ["GIS"], "learner_level": "beginner",
                                                        "limit": 2})
        self.assertFalse(result.is_error)
        data = result.structured_content
        self.assertEqual([c["id"] for c in data["courses"]], [2, 3])  # advanced SAR moved to the end, cut
        self.assertEqual(data["total"], 3)
        self.assertEqual(data["courses"][0]["level"], "beginner")
        self.assertIsNone(data["courses"][1]["level"])

    async def test_inputs_are_bounded(self):
        bad = [
            ("search_courses", {"target_skills": []}),
            ("search_courses", {"target_skills": ["GIS"] * (ms.MAX_SKILLS + 1)}),
            ("search_courses", {"target_skills": ["x" * (ms.MAX_SKILL_CHARS + 1)]}),
            ("search_courses", {"target_skills": ["GIS"], "limit": 0}),
            ("search_courses", {"target_skills": ["GIS"], "learner_level": "expert"}),
            ("extract_profile", {"description": "x" * (ms.MAX_DESCRIPTION_CHARS + 1)}),
            ("extract_profile", {"description": ""}),
        ]
        for name, args in bad:
            with self.subTest(name=name, args=str(args)[:60]):
                self.assertTrue((await self.call(name, args)).is_error)

    async def test_check_prerequisites(self):
        result = await self.call("check_prerequisites", {"course_id": 3, "known_skills": ["Intro to GIS"]})
        self.assertFalse(result.is_error)
        data = result.structured_content
        self.assertEqual((data["title"], data["unlocked"]), ("Python for GIS", True))
        self.assertEqual([g["met"] for g in data["groups"]], [True, False])

    async def test_check_prerequisites_unknown_course(self):
        result = await self.call("check_prerequisites", {"course_id": 99, "known_skills": []})
        self.assertTrue(result.is_error)
        self.assertIn("No course with id 99", result.content[0].text)

    async def test_extract_profile(self):
        profile = pt.Profile(title="T", level="beginner", current_skills=["Surveying"], target_skills=["GIS"])
        with patch.object(pt, "extract_profile", return_value=profile), \
                patch("src.agent.llm_client.get_llm_client"):
            result = await self.call("extract_profile", {"description": "I am a surveyor"})
        self.assertEqual(result.structured_content["target_skills"], ["GIS"])

    async def test_extract_profile_failure_is_explained(self):
        with patch.object(pt, "extract_profile", return_value=None), \
                patch("src.agent.llm_client.get_llm_client"):
            result = await self.call("extract_profile", {"description": "?"})
        self.assertTrue(result.is_error)
        self.assertIn("no valid profile", result.content[0].text)

    async def test_build_path(self):
        built = pt.PathResult(
            trajectory=[{"title": "Intro to GIS", "description": "long text", "aim": "Maps.",
                         "skills_gained": ["GIS"], "covered_skills": ["GIS"], "credits": "5",
                         "duration": 140, "uri": "u2"}],
            skills_covered=["GIS"], skills_missing=["Python"])
        with patch.object(pt, "build_path", return_value=built) as build:
            result = await self.call("build_path", {"current_skills": ["Surveying"],
                                                    "target_skills": ["GIS", "Python"]})
        data = result.structured_content
        self.assertEqual(data["steps"], [{"title": "Intro to GIS", "aim": "Maps.", "skills_gained": ["GIS"],
                                          "covered_skills": ["GIS"], "credits": "5", "url": "u2",
                                          "assumed_background": [], "unlocks": None}])
        self.assertEqual(data["skills_missing"], ["Python"])
        self.assertEqual(build.call_args.args[:2], (["Surveying"], ["GIS", "Python"]))

    async def test_description_joins_the_course_query(self):
        with patch.object(pt, "search_courses", wraps=pt.search_courses) as search:
            await self.call("search_courses", {"target_skills": ["GIS"], "description": "I love maps."})
            await self.call("build_path", {"current_skills": [], "target_skills": ["GIS"]})
        self.assertEqual([c.kwargs["learner_text"] for c in search.call_args_list], ["I love maps.", None])


if __name__ == "__main__":
    unittest.main()
