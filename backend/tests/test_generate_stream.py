"""/generate/stream (D40): the /generate work, reporting each stage as NDJSON.

Fake LLM, database and path builder; no network, no models.
"""
import json
import unittest
from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from src import tracing
from src.agent.llm_client import LLMError

PROFILE = json.dumps({
    "title": "T", "description": "D",
    "current_profile": {"skills": ["Surveying"]},
    "future_profile": {"target_job": "GIS Analyst", "skills": ["GIS"]},
})


class FakeLLM:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = 0

    def generate(self, prompt, temperature=0.2):
        self.calls += 1
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class StreamTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import create_app
        from src.api.auth.limiter import limiter
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)
        cls.app.config["JWT_TOKEN_LOCATION"] = ["headers"]  # the app uses cookies + CSRF
        cls.limiter = limiter
        with cls.app.app_context():
            from flask_jwt_extended import create_access_token
            cls.auth = {"Authorization": f"Bearer {create_access_token(identity='learner')}"}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    @contextmanager
    def fakes(self, llm, build_error=None):
        normalizer = MagicMock()
        normalizer.normalize_list.side_effect = lambda skills: list(skills)
        path = ([{"title": "Intro to GIS"}], {"skills_covered": ["GIS"], "skills_missing": []})
        build = {"side_effect": build_error} if build_error else {"return_value": path}
        with patch("src.api.v1.routes.db") as db, \
                patch("src.agent.course_vectors.ordered_courses_sql", return_value=[{"title": "Intro to GIS"}]), \
                patch("src.agent.course_levels.stored_course_ranks", return_value={}), \
                patch("src.agent.course_vectors.best_similarity_sql", return_value=0.9), \
                patch("src.api.v1.routes.get_llm_client", return_value=llm), \
                patch("src.agent.tools.path_tools.SkillNormalizer", return_value=normalizer), \
                patch("src.agent.tools.path_tools.build_trajectory", **build):
            yield db

    def stream(self, llm, body=None, build_error=None, headers=None):
        """POST /api/generate/stream; returns (response, list of decoded lines)."""
        with self.fakes(llm, build_error):
            response = self.app.test_client().post(
                "/api/generate/stream", json=body or {"description": "I am a surveyor"}, headers=headers or {})
            text = response.get_data(as_text=True)
        lines = [json.loads(line) for line in text.splitlines() if line.strip()]
        return response, lines

    def test_stages_then_the_result(self):
        response, lines = self.stream(FakeLLM(PROFILE))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/x-ndjson")
        self.assertEqual(response.headers["X-Accel-Buffering"], "no")
        self.assertEqual([line.get("stage") for line in lines[:-1]], ["reading", "searching", "checking", "building"])
        result = lines[-1]
        self.assertEqual((result["type"], result["status"]), ("result", 200))
        self.assertEqual(result["body"]["trajectory"], [{"title": "Intro to GIS"}])
        self.assertEqual(result["body"]["status"], "ok")
        self.assertIn("trace_id", result["body"])
        self.assertIsNone(result["body"]["session_id"])

    def test_result_matches_plain_generate(self):
        _, lines = self.stream(FakeLLM(PROFILE))
        with self.fakes(FakeLLM(PROFILE)):
            plain = self.app.test_client().post("/api/generate", json={"description": "I am a surveyor"})
        self.assertEqual(lines[-1]["body"], plain.get_json())

    def test_each_stage_is_sent_before_its_work(self):
        llm = FakeLLM(PROFILE)
        with self.fakes(llm):
            response = self.app.test_client().post(
                "/api/generate/stream", json={"description": "I am a surveyor"}, buffered=False)
            chunks = iter(response.response)
            first = json.loads(next(chunks))
            self.assertEqual(first, {"type": "stage", "stage": "reading"})
            self.assertEqual(llm.calls, 0)  # the model is asked only after "reading" went out
            self.assertEqual(json.loads(next(chunks))["stage"], "searching")
            self.assertEqual(llm.calls, 1)
            list(chunks)
            response.close()

    def test_model_failure_comes_as_the_result(self):
        response, lines = self.stream(FakeLLM(*[LLMError("refused")] * 3))
        self.assertEqual(response.status_code, 200)  # the stream had started
        self.assertEqual([line.get("stage") for line in lines[:-1]], ["reading"])
        self.assertEqual(lines[-1]["status"], 503)
        self.assertEqual(lines[-1]["body"]["reason"], "model_unavailable")

    def test_internal_error_comes_as_the_result(self):
        with self.assertLogs(level="ERROR"):
            _, lines = self.stream(FakeLLM(PROFILE), build_error=RuntimeError("boom"))
        self.assertEqual(lines[-1]["status"], 500)
        self.assertEqual(lines[-1]["body"]["reason"], "internal_error")
        self.assertNotIn("boom", json.dumps(lines))

    def test_bad_requests_are_answered_at_once(self):
        llm = FakeLLM(PROFILE)
        with self.fakes(llm):
            response = self.app.test_client().post("/api/generate/stream", json={"description": " "})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.mimetype, "application/json")
        self.assertIn("error", response.get_json())
        self.assertEqual(llm.calls, 0)

    def test_unknown_session_is_answered_at_once(self):
        llm = FakeLLM(PROFILE)
        with self.fakes(llm), patch("src.api.v1.routes.chat_store.find_session", return_value=None):
            response = self.app.test_client().post(
                "/api/generate/stream", json={"description": "I am a surveyor", "session_id": "a" * 32},
                headers=self.auth)
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()["reason"], "session_not_found")
        self.assertEqual(llm.calls, 0)


if __name__ == "__main__":
    unittest.main()
