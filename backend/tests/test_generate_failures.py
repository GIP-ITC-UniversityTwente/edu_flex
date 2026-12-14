"""Clear failures on /generate (Phase 3 step 3c): status codes and reasons for
model failures, and a `status` explaining empty paths. Fake LLM, database and
path builder; no network, no models."""
import json
import unittest
from unittest.mock import MagicMock, patch

from src import tracing
from src.agent.llm_client import LLMError, LLMTimeout
from src.agent.tools.path_tools import (CLARIFICATION_QUESTION, NO_CHANGE_HINT, PathResult, Profile, clarification,
                                        conversation_status, conversation_text, path_status)

PROFILE = {
    "title": "T", "description": "D",
    "current_profile": {"skills": ["Surveying"]},
    "future_profile": {"target_job": "GIS Analyst", "skills": ["GIS"]},
}
NO_GOAL = dict(PROFILE, future_profile={"target_job": "", "skills": []})


class ScriptedLLM:
    def __init__(self, *replies):
        self.replies = list(replies)

    def generate(self, prompt, temperature=0.2):
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class PathStatusTests(unittest.TestCase):
    def test_statuses(self):
        goal = Profile(target_skills=["GIS"])
        some = PathResult(trajectory=[{"title": "GIS"}], skills_covered=["GIS"], skills_missing=[])
        none = PathResult(trajectory=[], skills_covered=[], skills_missing=["GIS"])
        self.assertEqual(path_status(goal, some), "ok")
        self.assertEqual(path_status(goal, none), "no_matching_courses")
        self.assertEqual(path_status(Profile(), none), "no_learning_goal")

    def test_clarification_only_without_a_learning_goal(self):
        self.assertEqual(clarification("no_learning_goal"), CLARIFICATION_QUESTION)
        self.assertIsNone(clarification("no_matching_courses"))
        self.assertIsNone(clarification("ok"))

    def test_follow_up_without_a_goal_asks_for_no_change(self):  # D45
        self.assertEqual(conversation_status("no_learning_goal", True), "no_change")
        self.assertEqual(clarification("no_change"), NO_CHANGE_HINT)
        self.assertEqual(conversation_status("no_learning_goal", False), "no_learning_goal")
        for status in ("ok", "no_matching_courses"):
            self.assertEqual(conversation_status(status, True), status)

    def test_conversation_text_joins_earlier_messages_or_keeps_the_description(self):  # D45
        self.assertEqual(conversation_text("hello", ["I'm a hydrologist.", "I know Python."]),
                         "I'm a hydrologist.\nI know Python.\nhello")
        self.assertEqual(conversation_text("I am a surveyor"), "I am a surveyor")
        self.assertEqual(conversation_text("I am a surveyor", []), "I am a surveyor")


class GenerateFailureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import create_app
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)

    def post(self, llm, trajectory=({"title": "Intro to GIS"},), build_error=None):
        normalizer = MagicMock()
        normalizer.normalize_list.side_effect = lambda skills: list(skills)
        path = (list(trajectory), {"skills_covered": [], "skills_missing": [] if trajectory else ["GIS"]})
        build = {"side_effect": build_error} if build_error else {"return_value": path}
        with patch("src.api.v1.routes.db") as db, \
                patch("src.agent.course_vectors.ordered_courses_sql", return_value=[{"title": "Intro to GIS"}]), \
                patch("src.agent.course_levels.stored_course_ranks", return_value={}), \
                patch("src.agent.course_vectors.best_similarity_sql", return_value=0.9), \
                patch("src.api.v1.routes.get_llm_client", return_value=llm), \
                patch("src.agent.tools.path_tools.SkillNormalizer", return_value=normalizer), \
                patch("src.agent.tools.path_tools.build_trajectory", **build):
            response = self.app.test_client().post("/api/generate", json={"description": "I am a surveyor"})
        return response, db

    def test_model_failures_map_to_status_and_reason(self):
        cases = {
            "timeout": (ScriptedLLM(LLMTimeout("slow")), 504, "model_timeout"),
            "unavailable": (ScriptedLLM(*[LLMError("refused")] * 3), 503, "model_unavailable"),
            "invalid": (ScriptedLLM("x", "y", "z"), 502, "model_invalid_output"),
        }
        for name, (llm, status, reason) in cases.items():
            with self.subTest(name):
                response, _ = self.post(llm)
                self.assertEqual(response.status_code, status)
                body = response.get_json()
                self.assertEqual(body["reason"], reason)
                self.assertTrue(body["error"])

    def test_unexpected_error_is_500_logged_and_rolled_back(self):
        with self.assertLogs(level="ERROR") as logs:
            response, db = self.post(ScriptedLLM(json.dumps(PROFILE)), build_error=RuntimeError("boom"))
        self.assertIn("Path generation failed", logs.output[-1])
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json()["reason"], "internal_error")
        self.assertNotIn("boom", response.get_data(as_text=True))
        db.session.rollback.assert_called_once()

    def test_status_explains_paths(self):
        cases = {
            "ok": (PROFILE, ({"title": "Intro to GIS"},)),
            "no_matching_courses": (PROFILE, ()),
            "no_learning_goal": (NO_GOAL, ()),
        }
        for status, (profile, trajectory) in cases.items():
            with self.subTest(status):
                response, _ = self.post(ScriptedLLM(json.dumps(profile)), trajectory=trajectory)
                self.assertEqual(response.status_code, 200)
                body = response.get_json()
                self.assertEqual(body["status"], status)
                self.assertIn("clarification", body)
                self.assertEqual(body["clarification"],
                                 CLARIFICATION_QUESTION if status == "no_learning_goal" else None)


if __name__ == "__main__":
    unittest.main()
