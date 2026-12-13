"""Input validation on /generate (Phase 3 step 3): type, empty and length checks
before anything is stored or sent to the model. Fake LLM, database and builder."""
import json
import unittest
from unittest.mock import MagicMock, patch

from src import tracing
from src.api.v1.routes import GENERATE_MAX_CHARS, _generate_input

VALID = json.dumps({
    "title": "T", "description": "D",
    "current_profile": {"skills": ["Surveying"]},
    "future_profile": {"target_job": "GIS Analyst", "skills": ["GIS"]},
})


class GenerateInputTests(unittest.TestCase):
    def test_accepts_and_trims(self):
        self.assertEqual(_generate_input({"description": "  I am a surveyor \n"}), ("I am a surveyor", None))

    def test_accepts_the_limit(self):
        text = "a" * GENERATE_MAX_CHARS
        self.assertEqual(_generate_input({"description": text}), (text, None))

    def test_refusals(self):
        cases = {
            "not an object": (["description"], 400),
            "no body": (None, 400),
            "missing": ({}, 400),
            "null": ({"description": None}, 400),
            "number": ({"description": 42}, 400),
            "list": ({"description": ["a"]}, 400),
            "empty": ({"description": ""}, 400),
            "whitespace": ({"description": " \n\t "}, 400),
            "too long": ({"description": "a" * (GENERATE_MAX_CHARS + 1)}, 413),
        }
        for name, (body, status) in cases.items():
            with self.subTest(name):
                description, problem = _generate_input(body)
                self.assertIsNone(description)
                self.assertEqual(problem[1], status)

    def test_trimmed_length_counts(self):
        text = " " * 10 + "a" * GENERATE_MAX_CHARS + " " * 10
        self.assertEqual(_generate_input({"description": text})[0], "a" * GENERATE_MAX_CHARS)


class GenerateRouteInputTests(unittest.TestCase):
    """The route refuses bad input before storing a chat message or calling the model."""

    @classmethod
    def setUpClass(cls):
        from src import create_app
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)

    def post(self, **kwargs):
        llm = MagicMock()
        llm.generate.return_value = VALID
        normalizer = MagicMock()
        normalizer.normalize_list.side_effect = lambda skills: list(skills)
        path = ([{"title": "Intro to GIS"}], {"skills_covered": ["GIS"], "skills_missing": []})
        with patch("src.api.v1.routes.db") as db, \
                patch("src.agent.course_vectors.ordered_courses_sql", return_value=[{"title": "Intro to GIS"}]), \
                patch("src.agent.course_levels.stored_course_ranks", return_value={}), \
                patch("src.agent.course_vectors.best_similarity_sql", return_value=0.9), \
                patch("src.api.v1.routes.get_llm_client", return_value=llm), \
                patch("src.agent.tools.path_tools.SkillNormalizer", return_value=normalizer), \
                patch("src.agent.tools.path_tools.build_trajectory", return_value=path):
            response = self.app.test_client().post("/api/generate", **kwargs)
        return response, db, llm

    def test_refused_before_storing_or_calling_the_model(self):
        bodies = {
            "missing": {"json": {}},
            "number": {"json": {"description": 5}},
            "too long": {"json": {"description": "a" * (GENERATE_MAX_CHARS + 1)}},
            "not json": {"data": "description=hi", "content_type": "text/plain"},
            "json list": {"json": ["hi"]},
        }
        for name, kwargs in bodies.items():
            with self.subTest(name):
                response, db, llm = self.post(**kwargs)
                self.assertIn(response.status_code, (400, 413))
                self.assertIn("error", response.get_json())
                db.session.add.assert_not_called()
                llm.generate.assert_not_called()

    def test_too_long_is_413(self):
        response, _, _ = self.post(json={"description": "a" * (GENERATE_MAX_CHARS + 1)})
        self.assertEqual(response.status_code, 413)

    def test_valid_input_is_trimmed_and_sent(self):
        # Anonymous: sent to the model trimmed, not stored (D30; logged-in storage in test_chat_history)
        response, db, llm = self.post(json={"description": "  I am a surveyor  "})
        self.assertEqual(response.status_code, 200)
        self.assertIn("I am a surveyor", llm.generate.call_args.args[0])
        self.assertNotIn("  I am a surveyor  ", llm.generate.call_args.args[0])
        db.session.add.assert_not_called()


if __name__ == "__main__":
    unittest.main()
