"""Tests for author-chosen course levels: set_author_level and the course routes
that store and return them. Mocked session and models; no database, no models."""
import unittest
from unittest.mock import MagicMock, patch

from src.agent import course_levels as cl

COURSE = {"title": "Intro to GIS", "organization": "ITC", "credits": "5",
          "aim": "Maps.", "skills_gained": ["GIS"], "prerequisite_skills": [["Maths"]]}


class AsLevelTests(unittest.TestCase):
    def test_known_levels_pass_case_and_space_ignored(self):
        self.assertEqual(cl.as_level("beginner"), "beginner")
        self.assertEqual(cl.as_level(" Advanced "), "advanced")

    def test_unknown_missing_and_non_strings_give_none(self):
        for value in ("unknown", "", None, "expert", 2, ["beginner"]):
            self.assertIsNone(cl.as_level(value), value)


class SetAuthorLevelTests(unittest.TestCase):
    def course(self):
        c = MagicMock()
        c.id = 7
        c.to_dict.return_value = COURSE
        return c

    def run_set(self, stored_row, difficulty):
        from src import db
        session = MagicMock()
        session.get.return_value = stored_row
        with patch.object(db, "session", session):
            changed = cl.set_author_level(self.course(), difficulty)
        return changed, session

    def test_new_level_adds_author_row(self):
        changed, session = self.run_set(None, "intermediate")
        self.assertTrue(changed)
        row = session.add.call_args[0][0]
        self.assertEqual((row.course_id, row.level, row.source), (7, "intermediate", "author"))
        self.assertEqual(row.text_sha, cl.level_sha(COURSE))

    def test_unknown_keeps_stored_level_and_reads_nothing(self):
        row = MagicMock(level="advanced", source="llm-reviewed")
        for value in ("unknown", None):
            changed, session = self.run_set(row, value)
            self.assertFalse(changed)
            session.get.assert_not_called()
        self.assertEqual((row.level, row.source), ("advanced", "llm-reviewed"))

    def test_same_level_keeps_row_and_source(self):
        row = MagicMock(level="beginner", source="llm-reviewed", text_sha="old")
        changed, session = self.run_set(row, "beginner")
        self.assertFalse(changed)
        self.assertEqual((row.source, row.text_sha), ("llm-reviewed", "old"))
        session.add.assert_not_called()

    def test_changed_level_overwrites_row_as_author(self):
        row = MagicMock(level="beginner", source="llm-reviewed", text_sha="old")
        changed, session = self.run_set(row, "advanced")
        self.assertTrue(changed)
        self.assertEqual((row.level, row.source, row.text_sha),
                         ("advanced", "author", cl.level_sha(COURSE)))
        session.add.assert_not_called()


class CourseRouteLevelTests(unittest.TestCase):
    """Course create, edit and get with the database and level helpers replaced."""

    @classmethod
    def setUpClass(cls):
        from src import create_app
        from src.api.auth.limiter import limiter
        from src import tracing
        # _initialised: create_app() must not install a trace provider (test_tracing sets its own)
        with patch("src.agent.embeddings.warm_up"), patch.object(tracing, "_initialised", True):
            cls.app = create_app(random_keys_if_missing=True)
        cls.app.config["JWT_TOKEN_LOCATION"] = ["headers"]  # the app uses cookies + CSRF
        cls.limiter = limiter
        with cls.app.app_context():
            from flask_jwt_extended import create_access_token
            cls.headers = {"Authorization": f"Bearer {create_access_token(identity='u1')}"}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def course(self):
        c = MagicMock()
        c.id = 7
        c.is_public = True
        c.to_dict.return_value = {"id": 7, "title": "Intro to GIS"}
        return c

    def call(self, method, url, body=None, levels=None, set_level=None, lookup=None):
        course = self.course()
        with patch("src.api.v1.routes.db") as db, \
                patch("src.api.v1.routes.Course") as course_model, \
                patch("src.api.v1.routes.get_user_by_id", return_value={"id": "u1"}), \
                patch("src.api.v1.routes.is_admin", return_value=True), \
                patch("src.api.v1.routes.refresh_course_embedding", return_value=False), \
                patch("src.api.v1.routes.set_author_level",
                      side_effect=set_level or (lambda c, d: cl.as_level(d) is not None)) as setter, \
                patch("src.api.v1.routes.course_difficulties",
                      side_effect=lookup or (lambda ids: {7: levels} if levels else {})):
            course_model.return_value = course
            course_model.query.get_or_404.return_value = course
            self.course_model = course_model
            response = getattr(self.app.test_client(), method)(
                url, json=body, headers=self.headers)
        return response, db, setter, course

    def test_create_stores_author_level_and_returns_it(self):
        response, db, setter, course = self.call(
            "post", "/v1/courses", {"title": "T", "content": "C", "difficulty": "advanced"},
            levels="advanced")
        self.assertEqual(response.status_code, 201)
        setter.assert_called_once_with(course, "advanced")
        self.assertEqual(db.session.commit.call_count, 2)  # the course, then its level
        self.assertEqual(response.get_json()["difficulty"], "advanced")

    def test_create_stores_organization(self):
        # F35: the course form requires organization when editing, so create must keep it
        response, _, _, _ = self.call(
            "post", "/v1/courses", {"title": "T", "content": "C", "organization": "ITC"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.course_model.call_args.kwargs["organization"], "ITC")

    def test_create_without_level_returns_unknown(self):
        response, db, setter, _ = self.call(
            "post", "/v1/courses", {"title": "T", "content": "C", "difficulty": "unknown"})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(db.session.commit.call_count, 1)
        self.assertEqual(response.get_json()["difficulty"], "unknown")

    def test_level_failure_keeps_the_course(self):
        def fail(course, difficulty):
            raise RuntimeError("db down")
        with self.assertLogs(level="ERROR"):
            response, db, _, _ = self.call(
                "post", "/v1/courses", {"title": "T", "content": "C", "difficulty": "beginner"},
                set_level=fail)
        self.assertEqual(response.status_code, 201)
        db.session.rollback.assert_called_once()

    def test_edit_passes_level_and_returns_stored_one(self):
        response, _, setter, course = self.call(
            "put", "/v1/courses/7", {"title": "New", "difficulty": "beginner"}, levels="beginner")
        self.assertEqual(response.status_code, 200)
        setter.assert_called_once_with(course, "beginner")
        self.assertEqual(response.get_json()["data"]["difficulty"], "beginner")

    def test_edit_without_difficulty_writes_no_level(self):
        response, db, setter, course = self.call("put", "/v1/courses/7", {"title": "New"},
                                                 levels="intermediate")
        self.assertEqual(response.status_code, 200)
        setter.assert_called_once_with(course, None)
        self.assertEqual(db.session.commit.call_count, 1)
        self.assertEqual(response.get_json()["data"]["difficulty"], "intermediate")

    def test_get_returns_stored_level(self):
        response, _, _, _ = self.call("get", "/v1/courses/7", levels="intermediate")
        self.assertEqual(response.get_json()["difficulty"], "intermediate")

    def test_lookup_failure_gives_unknown(self):
        def fail(ids):
            raise RuntimeError("db down")
        with self.assertLogs(level="ERROR"):
            response, _, _, _ = self.call("get", "/v1/courses/7", lookup=fail)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["difficulty"], "unknown")


if __name__ == "__main__":
    unittest.main()
