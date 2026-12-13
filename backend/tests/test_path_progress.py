"""Progress on saved paths (D38): the owner ticks the courses they finished.

Route tests replace the database, the path query and the progress store
(path_progress uses a PostgreSQL array, which SQLite lacks); no network, no
PostgreSQL.
"""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from src import tracing
from src.models.path_progress import PathProgress
from src.store import progress as progress_store

COURSES = ["Earth Observation", "SAR Basics", "Flood Mapping"]


def saved_path(owner="owner", public=False):
    path = SimpleNamespace(user_id=owner, is_public=public,
                           learning_path={"courses": [{"label": t} for t in COURSES]})
    path.to_dict = lambda: {"id": 7, "author_id": path.user_id}
    return path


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
            cls.headers = {uid: {"Authorization": f"Bearer {create_access_token(identity=uid)}"}
                           for uid in ("owner", "other", "admin")}
        cls.headers[None] = {}

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def call(self, method, user, path, body=None, stored=(), read_error=None):
        """Request /api/paths/7[/progress] as `user`. Returns (status, json, db mock, store mock)."""
        model = MagicMock()
        model.query.get_or_404.return_value = path
        store = MagicMock()
        store.completed_courses.side_effect = read_error or (lambda _id: list(stored))
        url = "/api/paths/7/progress" if method == "PUT" else "/api/paths/7"
        with patch("src.api.v1.routes.db") as db_, \
                patch("src.api.v1.routes.Path", model), \
                patch("src.api.v1.routes.is_admin", side_effect=lambda uid: uid == "admin"), \
                patch("src.api.v1.routes.progress_store", store):
            response = self.app.test_client().open(url, method=method, json=body, headers=self.headers[user])
        return response.status_code, response.get_json(), db_, store

    def test_owner_saves_ticks_in_path_order(self):
        status, body, db_, store = self.call(
            "PUT", "owner", saved_path(),
            {"completed_courses": ["Flood Mapping", " Earth Observation ", "Flood Mapping", ""]})
        self.assertEqual(status, 200)
        self.assertEqual(body, {"completed_courses": ["Earth Observation", "Flood Mapping"]})
        store.set_completed_courses.assert_called_once_with(7, ["Earth Observation", "Flood Mapping"])
        db_.session.commit.assert_called_once()

    def test_empty_list_clears_progress(self):
        status, body, _, store = self.call("PUT", "owner", saved_path(), {"completed_courses": []})
        self.assertEqual((status, body), (200, {"completed_courses": []}))
        store.set_completed_courses.assert_called_once_with(7, [])

    def test_only_the_owner_ticks(self):
        # progress is the learner's own: not another user, not an admin, even on a public path
        for user in ("other", "admin"):
            with self.subTest(user=user):
                status, _, db_, store = self.call("PUT", user, saved_path(public=True),
                                                  {"completed_courses": ["SAR Basics"]})
                self.assertEqual(status, 403)
                store.set_completed_courses.assert_not_called()
                db_.session.commit.assert_not_called()
        status, *_ = self.call("PUT", None, saved_path(), {"completed_courses": []})
        self.assertEqual(status, 401)

    def test_bad_bodies_are_refused(self):
        for body in ({}, {"completed_courses": "SAR Basics"}, {"completed_courses": [1]},
                     {"completed_courses": ["Not On This Path"]}, {"completed_courses": ["SAR Basics"] * 101}):
            with self.subTest(body=str(body)[:40]):
                status, json_, _, store = self.call("PUT", "owner", saved_path(), body)
                self.assertEqual(status, 400)
                self.assertIn("error", json_)
                store.set_completed_courses.assert_not_called()

    def test_save_failure_is_an_internal_error(self):
        model = MagicMock()
        model.query.get_or_404.return_value = saved_path()
        with patch("src.api.v1.routes.db") as db_, patch("src.api.v1.routes.Path", model), \
                patch("src.api.v1.routes.progress_store") as store, self.assertLogs(level="ERROR"):
            db_.session.commit.side_effect = RuntimeError("relation path_progress does not exist")
            response = self.app.test_client().put("/api/paths/7/progress", json={"completed_courses": []},
                                                  headers=self.headers["owner"])
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("path_progress", response.get_data(as_text=True))
        db_.session.rollback.assert_called_once()
        store.set_completed_courses.assert_called_once()

    def test_owner_sees_progress_others_do_not(self):
        status, body, *_ = self.call("GET", "owner", saved_path(), stored=["SAR Basics"])
        self.assertEqual((status, body["completed_courses"]), (200, ["SAR Basics"]))
        for user in ("other", None):
            with self.subTest(user=user):
                status, body, _, store = self.call("GET", user, saved_path(public=True), stored=["SAR Basics"])
                self.assertEqual(status, 200)
                self.assertNotIn("completed_courses", body)
                store.completed_courses.assert_not_called()

    def test_path_loads_when_progress_cannot_be_read(self):
        with self.assertLogs(level="WARNING"):
            status, body, db_, _ = self.call("GET", "owner", saved_path(),
                                             read_error=RuntimeError("relation path_progress does not exist"))
        self.assertEqual((status, body["completed_courses"]), (200, []))
        db_.session.rollback.assert_called_once()


class StoreTests(unittest.TestCase):
    def test_reads_and_writes_one_row_per_path(self):
        with patch("src.store.progress.db") as db_:
            db_.session.get.return_value = None
            self.assertEqual(progress_store.completed_courses(7), [])
            progress_store.set_completed_courses(7, ["SAR Basics"])
            added = db_.session.add.call_args.args[0]
            self.assertIsInstance(added, PathProgress)
            self.assertEqual((added.path_id, added.completed_courses), (7, ["SAR Basics"]))

            row = PathProgress(path_id=7, completed_courses=["SAR Basics"])
            db_.session.get.return_value = row
            self.assertEqual(progress_store.completed_courses(7), ["SAR Basics"])
            progress_store.set_completed_courses(7, [])
            self.assertEqual(row.completed_courses, [])
            db_.session.add.assert_called_once()  # the existing row was updated, not added again


if __name__ == "__main__":
    unittest.main()
