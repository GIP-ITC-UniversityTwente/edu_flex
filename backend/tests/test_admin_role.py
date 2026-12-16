"""Admin role (F25): any user adds courses; owners or admins change courses, profiles and paths.

The lookup runs on an in-memory SQLite database with the user and admin tables.
Route tests replace the database and the models' queries (course, profile and
path use PostgreSQL arrays, which SQLite lacks); no network, no PostgreSQL.
"""
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from flask import Flask

from src import db, tracing
from src.models.admin import AdminUser
from src.models.user import User
from src.store.user import is_admin


class IsAdminTests(unittest.TestCase):
    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
        db.init_app(self.app)
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.metadata.create_all(db.engine, tables=[User.__table__, AdminUser.__table__])
        db.session.add_all([User(id="admin", email="a@example.org"), User(id="u1", email="b@example.org"),
                            AdminUser(user_id="admin")])
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        self.ctx.pop()

    def test_only_granted_users_are_admins(self):
        self.assertTrue(is_admin("admin"))
        self.assertFalse(is_admin("u1"))
        self.assertFalse(is_admin("nobody"))
        self.assertFalse(is_admin(None))
        self.assertFalse(is_admin(""))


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

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = False

    def tearDown(self):
        self.limiter.enabled = self._enabled

    def call(self, method, url, user, item=None, body=None):
        """Request as `user`; `item` is what the model query returns. Returns (status, db mock)."""
        query = MagicMock()
        query.get_or_404.return_value = item
        model = MagicMock(query=query)
        with patch("src.api.v1.routes.db") as db_, \
                patch("src.api.v1.routes.get_user_by_id", side_effect=lambda uid: {"id": uid}), \
                patch("src.api.v1.routes.is_admin", side_effect=lambda uid: uid == "admin"), \
                patch("src.api.v1.routes.Course", model), \
                patch("src.api.v1.routes.Profile", model), \
                patch("src.api.v1.routes.Path", model), \
                patch("src.api.v1.routes._refresh_embedding"), \
                patch("src.api.v1.routes._set_level"), \
                patch("src.api.v1.routes._with_difficulty", side_effect=lambda cs: [{} for _ in cs]):
            response = self.app.test_client().open(url, method=method, json=body if body is not None else {},
                                                   headers=self.headers[user])
        return response.status_code, db_

    @staticmethod
    def owned(owner="owner"):
        item = SimpleNamespace(user_id=owner, title="T", is_public=False)
        item.to_dict = lambda: {"title": item.title}
        return item

    def test_any_user_adds_a_course(self):
        for user in ("other", "owner", "admin"):
            with self.subTest(user=user):
                status, db_ = self.call("POST", "/v1/courses", user, body={"title": "New"})
                self.assertEqual(status, 201)
                db_.session.commit.assert_called()

    def test_course_changes_owner_or_admin(self):
        for method, url in [("PATCH", "/v1/courses/1"), ("DELETE", "/v1/courses/1")]:
            with self.subTest(method=method, user="other"):
                item = self.owned()
                status, db_ = self.call(method, url, "other", item, {"title": "New"})
                self.assertEqual(status, 403)
                db_.session.commit.assert_not_called()
                db_.session.delete.assert_not_called()
                self.assertEqual(item.title, "T")  # unchanged
            for user in ("owner", "admin"):
                with self.subTest(method=method, user=user):
                    status, db_ = self.call(method, url, user, self.owned(), {"title": "New"})
                    self.assertEqual(status, 200)
                    db_.session.commit.assert_called()

    def test_profiles_and_paths_owner_or_admin(self):
        routes = [("PATCH", "/v1/profiles/1", {"title": "New"}), ("DELETE", "/v1/profiles/1", None),
                  ("PATCH", "/v1/paths/1", {"is_public": True}), ("DELETE", "/v1/paths/1", None)]
        for method, url, body in routes:
            with self.subTest(method=method, url=url, user="other"):
                item = self.owned()
                status, db_ = self.call(method, url, "other", item, body)
                self.assertEqual(status, 403)
                db_.session.commit.assert_not_called()
                db_.session.delete.assert_not_called()
                self.assertEqual((item.title, item.is_public), ("T", False))  # unchanged
            for user in ("owner", "admin"):
                with self.subTest(method=method, url=url, user=user):
                    status, db_ = self.call(method, url, user, self.owned(), body)
                    self.assertEqual(status, 200)
                    db_.session.commit.assert_called()

    def test_items_without_owner_are_admin_only(self):
        # legacy rows with no user_id must not count as owned by everyone
        status, _ = self.call("DELETE", "/v1/profiles/1", "other", self.owned(owner=None))
        self.assertEqual(status, 403)
        status, _ = self.call("DELETE", "/v1/profiles/1", "admin", self.owned(owner=None))
        self.assertEqual(status, 200)
        # the imported catalogue has no author: only admins change it
        status, _ = self.call("DELETE", "/v1/courses/1", "other", self.owned(owner=None))
        self.assertEqual(status, 403)
        status, _ = self.call("DELETE", "/v1/courses/1", "admin", self.owned(owner=None))
        self.assertEqual(status, 200)


class ProfileFlagTests(unittest.TestCase):
    """GET /auth/profile tells the frontend whether to offer course editing."""

    @classmethod
    def setUpClass(cls):
        RouteTests.setUpClass.__func__(cls)

    setUp = RouteTests.setUp
    tearDown = RouteTests.tearDown

    def profile(self, user):
        with patch("src.api.auth.routes.get_user_by_id",
                   side_effect=lambda uid: {"id": uid, "email": f"{uid}@example.org"}), \
                patch("src.api.auth.routes.is_admin", side_effect=lambda uid: uid == "admin"):
            response = self.app.test_client().get("/auth/profile", headers=self.headers[user])
        self.assertEqual(response.status_code, 200)
        return response.get_json()

    def test_flag_per_user(self):
        self.assertTrue(self.profile("admin")["is_admin"])
        self.assertFalse(self.profile("owner")["is_admin"])
        self.assertEqual(self.profile("owner")["email"], "owner@example.org")  # the rest is unchanged


if __name__ == "__main__":
    unittest.main()
