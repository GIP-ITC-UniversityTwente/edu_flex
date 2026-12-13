"""Feedback on generated paths (D39): thumbs up or down, by anyone.

Route tests replace the database and the feedback store (path_feedback uses
a PostgreSQL array, which SQLite lacks); no network, no PostgreSQL.
"""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src import tracing
from src.api.v1 import routes
from src.models.feedback import PathFeedback
from src.store import feedback as feedback_store

TRACE = "0123456789abcdef0123456789abcdef"
FEEDBACK_ID = "f" * 32
BODY = {"rating": -1, "reason": "  Too advanced for me.  ", "trace_id": TRACE,
        "course_titles": ["Earth Observation", " "], "target_title": "Flood mapper",
        "learner_text": "I am a hydrologist."}


class RouteTests(unittest.TestCase):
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
            cls.headers = {"learner": {"Authorization": f"Bearer {create_access_token(identity='learner')}"},
                           None: {}}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def call(self, method, url, body, user=None, content=False, row=None):
        """Returns (status, json, db mock, store mock, span mock)."""
        store = MagicMock()
        store.create_feedback.return_value = FEEDBACK_ID
        store.update_feedback.return_value = row
        with patch("src.api.v1.routes.db") as db_, \
                patch("src.api.v1.routes.feedback_store", store), \
                patch("src.api.v1.routes.content_enabled", return_value=content), \
                patch("src.api.v1.routes._record_feedback_span") as span:
            response = self.app.test_client().open(url, method=method, json=body, headers=self.headers[user])
        return response.status_code, response.get_json(), db_, store, span

    def test_anyone_gives_feedback(self):
        status, body, db_, store, span = self.call("POST", "/api/feedback", BODY)
        self.assertEqual((status, body), (201, {"id": FEEDBACK_ID}))
        store.create_feedback.assert_called_once_with(
            user_id=None, rating=-1, reason="Too advanced for me.", trace_id=TRACE,
            course_titles=["Earth Observation"], target_title="Flood mapper",
            learner_text=None)  # learner text only with TRACE_CONTENT on
        db_.session.commit.assert_called_once()
        span.assert_called_once_with(TRACE, -1, "Too advanced for me.")

    def test_logged_in_feedback_keeps_user_and_text_when_content_tracing_is_on(self):
        status, _, _, store, _ = self.call("POST", "/api/feedback", BODY, user="learner", content=True)
        self.assertEqual(status, 201)
        kwargs = store.create_feedback.call_args.kwargs
        self.assertEqual((kwargs["user_id"], kwargs["learner_text"]), ("learner", "I am a hydrologist."))

    def test_minimal_feedback(self):
        status, _, _, store, _ = self.call("POST", "/api/feedback", {"rating": 1})
        self.assertEqual(status, 201)
        kwargs = store.create_feedback.call_args.kwargs
        self.assertEqual((kwargs["rating"], kwargs["reason"], kwargs["trace_id"], kwargs["course_titles"]),
                         (1, None, None, []))

    def test_bad_bodies_are_refused(self):
        bad = [None, [], {}, {"rating": 0}, {"rating": True}, {"rating": "1"},
               {"rating": 1, "reason": 5}, {"rating": 1, "reason": "x" * 1001},
               {"rating": 1, "trace_id": "XYZ"}, {"rating": 1, "trace_id": TRACE.upper()},
               {"rating": 1, "course_titles": "A"}, {"rating": 1, "course_titles": ["x" * 301]},
               {"rating": 1, "course_titles": ["A"] * 51}, {"rating": 1, "target_title": 3},
               {"rating": 1, "learner_text": "x" * (routes.GENERATE_MAX_CHARS + 1)}]
        for body in bad:
            with self.subTest(body=str(body)[:50]):
                status, json_, db_, store, _ = self.call("POST", "/api/feedback", body)
                self.assertEqual(status, 400)
                self.assertIn("error", json_)
                store.create_feedback.assert_not_called()
                db_.session.commit.assert_not_called()

    def test_save_failure_is_an_internal_error(self):
        with patch("src.api.v1.routes.db") as db_, patch("src.api.v1.routes.feedback_store"), \
                self.assertLogs(level="ERROR"):
            db_.session.commit.side_effect = RuntimeError("relation path_feedback does not exist")
            response = self.app.test_client().post("/api/feedback", json={"rating": 1})
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("path_feedback", response.get_data(as_text=True))
        db_.session.rollback.assert_called_once()

    def test_holder_of_the_id_changes_feedback(self):
        row = SimpleNamespace(trace_id=TRACE)
        status, body, db_, store, span = self.call("PUT", f"/api/feedback/{FEEDBACK_ID}",
                                                   {"rating": 1, "reason": ""}, row=row)
        self.assertEqual((status, body), (200, {"id": FEEDBACK_ID}))
        store.update_feedback.assert_called_once_with(FEEDBACK_ID, 1, None)
        db_.session.commit.assert_called_once()
        span.assert_called_once_with(TRACE, 1, None)

    def test_unknown_or_malformed_ids_are_not_found(self):
        status, _, db_, _, _ = self.call("PUT", f"/api/feedback/{FEEDBACK_ID}", {"rating": 1}, row=None)
        self.assertEqual(status, 404)
        db_.session.commit.assert_not_called()
        status, _, _, store, _ = self.call("PUT", "/api/feedback/not-an-id", {"rating": 1})
        self.assertEqual(status, 404)
        store.update_feedback.assert_not_called()

    def test_update_needs_a_valid_rating(self):
        for body in (None, {}, {"rating": 2}, {"rating": 1, "reason": "x" * 1001}):
            with self.subTest(body=str(body)[:30]):
                status, _, _, store, _ = self.call("PUT", f"/api/feedback/{FEEDBACK_ID}", body,
                                                   row=SimpleNamespace(trace_id=None))
                self.assertEqual(status, 400)
                store.update_feedback.assert_not_called()


class TraceIdTests(unittest.TestCase):
    def test_trace_id_is_32_hex_or_none(self):
        valid = SimpleNamespace(get_span_context=lambda: SimpleNamespace(trace_id=0xABC, is_valid=True))
        self.assertEqual(routes._trace_id(valid), "0" * 29 + "abc")
        off = SimpleNamespace(get_span_context=lambda: SimpleNamespace(trace_id=0, is_valid=False))
        self.assertIsNone(routes._trace_id(off))


class StoreTests(unittest.TestCase):
    def test_create_and_update(self):
        with patch("src.store.feedback.db") as db_:
            first = feedback_store.create_feedback(rating=1, trace_id=TRACE)
            second = feedback_store.create_feedback(rating=1, trace_id=TRACE)
            self.assertRegex(first, r"^[0-9a-f]{32}$")
            self.assertNotEqual(first, second)
            added = db_.session.add.call_args_list[0].args[0]
            self.assertIsInstance(added, PathFeedback)
            self.assertEqual((added.id, added.rating, added.trace_id), (first, 1, TRACE))

            db_.session.get.return_value = None
            self.assertIsNone(feedback_store.update_feedback(first, -1, "why"))
            row = PathFeedback(id=first, rating=1)
            db_.session.get.return_value = row
            self.assertIs(feedback_store.update_feedback(first, -1, "why"), row)
            self.assertEqual((row.rating, row.reason), (-1, "why"))


if __name__ == "__main__":
    unittest.main()
