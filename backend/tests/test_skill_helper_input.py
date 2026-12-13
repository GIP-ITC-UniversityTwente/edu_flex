"""Input checks on the skill form helpers (F31): POST /api/generate/skills and
/api/profile/generate/skills refuse bad bodies before calling the model, with the
same description limit as /generate. The LLM is replaced; no network."""
import unittest
from unittest.mock import patch

from src import tracing
from src.api.v1.routes import FORM_TITLE_MAX_CHARS, GENERATE_MAX_CHARS

ROUTES = ("/api/generate/skills", "/api/profile/generate/skills")


class ScriptedLLM:
    def __init__(self, reply):
        self.reply = reply
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.reply


class SkillHelperInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import create_app
        from src.api.auth.limiter import limiter
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)
        cls.limiter = limiter

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def post(self, url, body):
        llm = ScriptedLLM('{"skills": ["GIS"], "prerequisite_skills": [], "title": "HACKED"}')
        with patch("src.api.v1.routes.get_llm_client", return_value=llm):
            response = self.app.test_client().post(url, json=body)
        return response, llm

    def test_refusals_never_reach_the_model(self):
        cases = {
            "no body": (None, 400),
            "not an object": (["x"], 400),
            "missing title": ({"description": "D"}, 400),
            "blank description": ({"label": "T", "description": "   "}, 400),
            "number": ({"label": "T", "description": 42}, 400),
            "list title": ({"label": ["T"], "description": "D"}, 400),
            "difficulty object": ({"label": "T", "description": "D", "difficulty": {}}, 400),
            "long description": ({"label": "T", "description": "a" * (GENERATE_MAX_CHARS + 1)}, 413),
            "long title": ({"label": "t" * (FORM_TITLE_MAX_CHARS + 1), "description": "D"}, 413),
        }
        for url in ROUTES:
            for name, (body, status) in cases.items():
                with self.subTest(url=url, case=name):
                    response, llm = self.post(url, body)
                    self.assertEqual(response.status_code, status)
                    self.assertIn("error", response.get_json())
                    self.assertEqual(llm.prompts, [])

    def test_valid_body_returns_only_the_expected_keys(self):
        response, llm = self.post(ROUTES[0], {"label": " Intro to GIS ", "description": "Maps.",
                                              "difficulty": "beginner"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"skills": ["GIS"], "prerequisite_skills": []})
        self.assertIn("Course title:\nIntro to GIS\n", llm.prompts[0])
        response, _ = self.post(ROUTES[1], {"label": "GIS Analyst", "description": "a" * GENERATE_MAX_CHARS})
        self.assertEqual((response.status_code, response.get_json()), (200, {"skills": ["GIS"]}))


if __name__ == "__main__":
    unittest.main()
