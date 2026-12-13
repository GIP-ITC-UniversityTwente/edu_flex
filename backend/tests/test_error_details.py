"""Error replies do not carry exception text (F29): a failed write or model call
answers 500 with a fixed message and reason "internal_error", and the exception goes
to the log. Database, models and LLM are replaced; no network, no PostgreSQL."""
import io
import json
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src import tracing

SECRET = 'duplicate key value violates unique constraint "course_pkey" DETAIL: Key (id)=(7)'


class ErrorDetailTests(unittest.TestCase):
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
            cls.auth = {"Authorization": f"Bearer {create_access_token(identity='admin')}"}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def check_hidden(self, response, logs, what):
        self.assertEqual(response.status_code, 500)
        body = response.get_json()
        self.assertEqual(body, {"error": f"{what}. Please try again.", "reason": "internal_error"})
        self.assertNotIn("course_pkey", response.get_data(as_text=True))
        self.assertTrue(any("course_pkey" in line for line in logs.output))  # operators still see it

    def test_failed_writes_hide_the_database_error(self):
        routes = [("PATCH", "/api/courses/7", "Course update failed"),
                  ("DELETE", "/api/courses/7", "Course deletion failed"),
                  ("PATCH", "/api/profiles/7", "Profile update failed"),
                  ("DELETE", "/api/profiles/7", "Profile deletion failed"),
                  ("PATCH", "/api/paths/7", "Publishing path failed"),
                  ("DELETE", "/api/paths/7", "Path deletion failed")]
        item = SimpleNamespace(user_id="admin", title="T", is_public=False)
        model = MagicMock()
        model.query.get_or_404.return_value = item
        for method, url, what in routes:
            with self.subTest(url=url, method=method), \
                    patch("src.api.v1.routes.db") as db_, \
                    patch("src.api.v1.routes.get_user_by_id", return_value={"id": "admin"}), \
                    patch("src.api.v1.routes.is_admin", return_value=True), \
                    patch("src.api.v1.routes.Course", model), \
                    patch("src.api.v1.routes.Profile", model), \
                    patch("src.api.v1.routes.Path", model), \
                    self.assertLogs(level="ERROR") as logs:
                db_.session.commit.side_effect = Exception(SECRET)
                response = self.app.test_client().open(url, method=method, json={"title": "New"},
                                                       headers=self.auth)
                self.check_hidden(response, logs, what)
                db_.session.rollback.assert_called_once()

    def test_failed_skill_generation_hides_the_error(self):
        for url, body in [("/api/generate/skills", {"description": "D", "label": "T"}),
                          ("/api/profile/generate/skills", {"description": "D", "label": "T"})]:
            with self.subTest(url=url), \
                    patch("src.api.v1.routes.get_llm_client", side_effect=Exception(SECRET)), \
                    self.assertLogs(level="ERROR") as logs:
                response = self.app.test_client().post(url, json=body)
                self.check_hidden(response, logs, "Skill generation failed")

    def test_bad_upload_still_says_where(self):
        # About the learner's own file, so the position is shown (and nothing internal)
        with patch("src.api.v1.routes.get_user_by_id", return_value={"id": "admin"}):
            response = self.app.test_client().post(
                "/api/profiles/import", headers=self.auth, content_type="multipart/form-data",
                data={"file": (io.BytesIO(b"{bad"), "profiles.json")})
        self.assertEqual(response.status_code, 400)
        self.assertIn("line 1 column 2", response.get_json()["msg"])

    def test_failed_profile_in_import_is_named_without_detail(self):
        upload = json.dumps([{"title": "Ok"}, {"title": "Broken"}]).encode()

        def profile(**fields):
            if fields["title"] == "Broken":
                raise Exception(SECRET)
            return SimpleNamespace(**fields)

        with patch("src.api.v1.routes.get_user_by_id", return_value={"id": "admin"}), \
                patch("src.api.v1.routes.db"), \
                patch("src.api.v1.routes.Profile", side_effect=profile), \
                self.assertLogs(level="WARNING") as logs:
            response = self.app.test_client().post(
                "/api/profiles/import", headers=self.auth, content_type="multipart/form-data",
                data={"file": (io.BytesIO(upload), "profiles.json")})
        body = response.get_json()
        self.assertEqual((response.status_code, body["processed_count"]), (200, 1))
        self.assertEqual(body["warnings"], ["Profile at index 1 failed to save: check its fields."])
        self.assertTrue(any("course_pkey" in line for line in logs.output))


if __name__ == "__main__":
    unittest.main()
