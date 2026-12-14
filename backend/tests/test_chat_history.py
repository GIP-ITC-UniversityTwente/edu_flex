"""Chat history of logged-in learners (Phase 3 step 4, D30).

Store tests run on an in-memory SQLite database with only the user and chat
tables. Route tests replace the store, the model and the path builder; no
network, no models, no PostgreSQL.
"""
import itertools
import json
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

from flask import Flask

from src import db, tracing
from src.models.chat import ChatSession, ChatSessionMessage
from src.models.user import User
from src.store import chat as store

RESPONSE = {"title": "Surveyor to GIS Analyst", "trajectory": [{"title": "Intro to GIS"}],
            "status": "ok", "clarification": None}


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
        db.init_app(self.app)
        self.ctx = self.app.app_context()
        self.ctx.push()
        tables = [User.__table__, ChatSession.__table__, ChatSessionMessage.__table__]
        db.metadata.create_all(db.engine, tables=tables)
        db.session.add_all([User(id="u1", email="a@example.org"), User(id="u2", email="b@example.org")])
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def test_new_session_then_continue(self):
        sid = store.save_turn("u1", None, "I am a surveyor", RESPONSE, "Surveyor to GIS Analyst")
        self.assertTrue(store.is_session_id(sid))
        session = store.find_session("u1", sid)
        self.assertEqual(store.save_turn("u1", session, "And Python?", RESPONSE, "ignored"), sid)
        got = store.get_session("u1", sid)
        self.assertEqual(got["title"], "Surveyor to GIS Analyst")
        self.assertEqual([(m["role"], m["content"]) for m in got["messages"]],
                         [("user", "I am a surveyor"), ("assistant", RESPONSE),
                          ("user", "And Python?"), ("assistant", RESPONSE)])

    @patch("src.store.chat._now")
    def test_list_is_per_user_newest_first_with_turns(self, now):
        # One second per turn: the real clock can give two turns the same time
        # (Windows), and the id then decides the order, which made this flaky.
        start = datetime(2026, 12, 11, tzinfo=timezone.utc)
        now.side_effect = (start + timedelta(seconds=i) for i in itertools.count())
        first = store.save_turn("u1", None, "one", RESPONSE, "First")
        second = store.save_turn("u1", None, "two", RESPONSE, "Second")
        store.save_turn("u2", None, "other", RESPONSE, "Other user")
        store.save_turn("u1", store.find_session("u1", first), "again", RESPONSE, "")
        sessions = store.list_sessions("u1")
        self.assertEqual([(s["id"], s["title"], s["turns"]) for s in sessions],
                         [(first, "First", 2), (second, "Second", 1)])
        self.assertEqual(store.list_sessions("nobody"), [])

    def test_other_users_sessions_are_not_found(self):
        sid = store.save_turn("u1", None, "mine", RESPONSE, "Mine")
        self.assertIsNone(store.find_session("u2", sid))
        self.assertIsNone(store.get_session("u2", sid))
        self.assertFalse(store.delete_session("u2", sid))
        self.assertIsNotNone(store.get_session("u1", sid))

    def test_delete_removes_session_and_messages(self):
        sid = store.save_turn("u1", None, "text", RESPONSE, "T")
        keep = store.save_turn("u1", None, "keep", RESPONSE, "K")
        self.assertTrue(store.delete_session("u1", sid))
        self.assertIsNone(store.get_session("u1", sid))
        self.assertEqual(ChatSessionMessage.query.filter_by(session_id=sid).count(), 0)
        self.assertEqual(ChatSessionMessage.query.filter_by(session_id=keep).count(), 2)

    def test_malformed_ids_are_not_found(self):
        for value in ("", "x" * 32, "ABCDEF" + "0" * 26, 42, None, ["a"]):
            self.assertIsNone(store.find_session("u1", value), value)
            self.assertFalse(store.is_session_id(value))

    def test_earlier_learner_messages_skip_rebuild_turns_and_keep_order(self):
        sid = store.save_turn("u1", None, "I am a surveyor", RESPONSE, "T")
        session = store.find_session("u1", sid)
        store.save_turn("u1", session, "Correct the path. Leave out: GIS.", dict(RESPONSE, learner_text="I am a surveyor"), "")
        store.save_turn("u1", session, "Add Python too", RESPONSE, "")
        self.assertEqual(store.earlier_learner_messages(session), ["I am a surveyor", "Add Python too"])
        self.assertEqual(store.earlier_learner_messages(None), [])

    def test_earlier_learner_messages_keep_the_newest_within_limits(self):
        sid = store.save_turn("u1", None, "one", RESPONSE, "T")
        session = store.find_session("u1", sid)
        for text in ("two", "three", "four"):
            store.save_turn("u1", session, text, RESPONSE, "")
        self.assertEqual(store.earlier_learner_messages(session, max_messages=2), ["three", "four"])
        self.assertEqual(store.earlier_learner_messages(session, max_chars=9), ["three", "four"])
        self.assertEqual(store.earlier_learner_messages(session, max_chars=3), [])

    def test_title_from_profile_else_learner_text(self):
        self.assertEqual(store.session_title(" Surveyor  to GIS ", "text"), "Surveyor to GIS")
        self.assertEqual(store.session_title("", "I like\n maps."), "I like maps.")
        long = store.session_title(None, "word " * 100)
        self.assertEqual(len(long), store.TITLE_CHARS)
        self.assertTrue(long.endswith("..."))


PROFILE = {
    "title": "Surveyor to GIS Analyst", "description": "D",
    "current_profile": {"skills": ["Surveying"]},
    "future_profile": {"target_job": "GIS Analyst", "skills": ["GIS"]},
}
SID = "0123456789abcdef0123456789abcdef"


class ScriptedLLM:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def generate(self, prompt, temperature=0.2):
        self.prompts.append(prompt)
        return self.replies.pop(0)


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
            cls.auth = {"Authorization": f"Bearer {create_access_token(identity='u1')}"}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def record(self, user_id, session, text, response, title):
        self.saved.append(json.dumps(response))
        return SID

    def generate(self, body, headers=None, found=None, save=None, earlier=(), url="/api/generate"):
        self.saved = []
        normalizer = MagicMock()
        normalizer.normalize_list.side_effect = lambda skills: list(skills)
        path = ([{"title": "Intro to GIS"}], {"skills_covered": ["GIS"], "skills_missing": []})
        llm = ScriptedLLM(json.dumps(PROFILE))
        with patch("src.api.v1.routes.db") as db_, \
                patch("src.agent.course_vectors.ordered_courses_sql",
                      return_value=[{"title": "Intro to GIS"}]) as self.sql, \
                patch("src.agent.course_levels.stored_course_ranks", return_value={}), \
                patch("src.agent.course_vectors.best_similarity_sql", return_value=0.9), \
                patch("src.api.v1.routes.get_llm_client", return_value=llm), \
                patch("src.agent.tools.path_tools.SkillNormalizer", return_value=normalizer), \
                patch("src.agent.tools.path_tools.build_trajectory", return_value=path), \
                patch.object(store, "find_session", return_value=found) as find, \
                patch.object(store, "earlier_learner_messages", return_value=list(earlier)) as self.earlier, \
                patch.object(store, "save_turn", **(save or {"side_effect": self.record})) as saver:
            response = self.app.test_client().post(url, json=body, headers=headers or {})
            response.get_data()  # a streamed answer runs while it is read
        return response, find, saver, llm, db_

    def test_anonymous_is_not_stored(self):
        response, find, saver, _, db_ = self.generate({"description": "I am a surveyor", "session_id": SID})
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.get_json()["session_id"])
        find.assert_not_called()
        saver.assert_not_called()
        db_.session.add.assert_not_called()
        db_.session.commit.assert_not_called()

    def test_logged_in_starts_a_session(self):
        response, find, saver, _, _ = self.generate({"description": "I am a surveyor"}, self.auth)
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual(body["session_id"], SID)
        find.assert_not_called()
        user_id, session, text, _, title = saver.call_args.args
        self.assertEqual((user_id, session, text, title), ("u1", None, "I am a surveyor", "Surveyor to GIS Analyst"))
        stored = json.loads(self.saved[0])  # as serialised when save_turn ran
        self.assertNotIn("session_id", stored)
        self.assertEqual(self.sql.call_args.args[3], "u1")  # own private courses too (F22)
        self.assertEqual(stored["trajectory"], body["trajectory"])
        self.assertIn("level", body)
        self.assertIn("trace_id", body)  # feedback refers to the path by it (D39)  # kept for /generate/refine (D37)

    def test_logged_in_continues_own_session(self):
        session = MagicMock()
        session.id = SID
        response, find, saver, _, _ = self.generate({"description": "More", "session_id": SID}, self.auth,
                                                    found=session)
        self.assertEqual(response.status_code, 200)
        find.assert_called_with("u1", SID)
        self.assertIs(saver.call_args.args[1], session)

    def test_stream_loads_the_session_again_while_streaming(self):
        # The session checked before the stream starts is detached from the database
        # session by the time the steps run; they look it up again (found live 2026-12-14).
        session = MagicMock()
        session.id = SID
        response, find, saver, _, _ = self.generate({"description": "More", "session_id": SID}, self.auth,
                                                    found=session, url="/api/generate/stream")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(find.call_count, 2)
        self.assertEqual(find.call_args_list[1].args, ("u1", SID))
        self.earlier.assert_called_once_with(session)
        self.assertIs(saver.call_args.args[1], session)
        self.assertIn('"session_id": "' + SID + '"', response.get_data(as_text=True))

    def test_continued_session_sends_earlier_messages_to_the_model(self):
        session = MagicMock()
        response, _, _, llm, _ = self.generate({"description": "Only the radar part.", "session_id": SID},
                                               self.auth, found=session, earlier=["I'm a hydrologist."])
        self.assertEqual(response.status_code, 200)
        self.earlier.assert_called_once_with(session)
        self.assertIn("Message 1: I'm a hydrologist.", llm.prompts[0])
        self.assertIn("<user_description>\nOnly the radar part.\n</user_description>", llm.prompts[0])

    def test_new_session_sends_no_earlier_messages(self):
        _, _, _, llm, _ = self.generate({"description": "I am a surveyor"}, self.auth)
        self.earlier.assert_not_called()
        self.assertNotIn("<earlier_messages>", llm.prompts[0])

    def test_unknown_session_is_404_before_the_model(self):
        for value in (SID, "not-an-id", 7):
            with self.subTest(value):
                response, _, saver, llm, _ = self.generate({"description": "More", "session_id": value},
                                                           self.auth, found=None)
                self.assertEqual(response.status_code, 404)
                self.assertEqual(response.get_json()["reason"], "session_not_found")
                self.assertEqual(len(llm.replies), 1)  # the model was not called
                saver.assert_not_called()

    def test_history_failure_still_returns_the_path(self):
        with self.assertLogs(level="ERROR") as logs:
            response, _, _, _, db_ = self.generate({"description": "I am a surveyor"}, self.auth,
                                                   save={"side_effect": RuntimeError("db down")})
        self.assertIn("Saving chat history failed", logs.output[-1])
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.get_json()["session_id"])
        self.assertEqual(response.get_json()["trajectory"], [{"title": "Intro to GIS"}])
        db_.session.rollback.assert_called_once()

    def call(self, method, url, headers=None, **store_returns):
        patches = [patch.object(store, name, return_value=value) for name, value in store_returns.items()]
        for p in patches:
            p.start()
        try:
            return getattr(self.app.test_client(), method)(url, headers=headers or {})
        finally:
            for p in patches:
                p.stop()

    def test_session_endpoints_need_login(self):
        for method, url in (("get", "/api/chat/sessions"), ("get", f"/api/chat/sessions/{SID}"),
                            ("delete", f"/api/chat/sessions/{SID}")):
            with self.subTest(f"{method} {url}"):
                self.assertEqual(self.call(method, url).status_code, 401)

    def test_list_get_delete(self):
        sessions = [{"id": SID, "title": "T", "turns": 1}]
        response = self.call("get", "/api/chat/sessions", self.auth, list_sessions=sessions)
        self.assertEqual(response.get_json(), {"sessions": sessions})
        response = self.call("get", f"/api/chat/sessions/{SID}", self.auth, get_session={"id": SID, "messages": []})
        self.assertEqual(response.status_code, 200)
        response = self.call("delete", f"/api/chat/sessions/{SID}", self.auth, delete_session=True)
        self.assertEqual(response.get_json(), {"status": "deleted", "id": SID})

    def test_missing_session_is_404(self):
        self.assertEqual(self.call("get", f"/api/chat/sessions/{SID}", self.auth, get_session=None).status_code, 404)
        self.assertEqual(self.call("delete", f"/api/chat/sessions/{SID}", self.auth,
                                   delete_session=False).status_code, 404)

    def test_skill_routes_no_longer_write_chat_messages(self):
        import src.api.v1.routes as routes
        self.assertFalse(hasattr(routes, "ChatMessage"))


if __name__ == "__main__":
    unittest.main()
