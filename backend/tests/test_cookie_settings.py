"""Cookie settings (F28): COOKIE_SECURE, COOKIE_SAMESITE and COOKIE_DOMAIN reach the login
cookies and the session cookie; SameSite=None without Secure refuses to start. The user
lookup is replaced; no database."""
import unittest
from unittest.mock import MagicMock, patch

from src import check_cookie_settings, create_app, tracing
from src.config import Config


def app_with(**settings):
    config = type("TestConfig", (Config,), settings)
    with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
        return create_app(config, random_keys_if_missing=True)


def login_cookies(app):
    """Attributes of each cookie set by a successful password login, without values."""
    user = MagicMock(password="hash")
    user.to_dict.return_value = {"id": "u1", "email": "a@example.org"}
    with patch("src.api.auth.routes.get_user_obj_by_email", return_value=user), \
            patch("src.api.auth.routes.check_password_hash", return_value=True):
        response = app.test_client().post("/auth/login", json={"email": "a@example.org", "password": "x"})
    assert response.status_code == 200, response.status_code
    return {h.split("=", 1)[0]: {a.strip() for a in h.split(";")[1:]} for h in response.headers.getlist("Set-Cookie")}


class CookieSettingTests(unittest.TestCase):
    def test_default_is_lax_and_not_secure(self):
        cookies = login_cookies(app_with())
        self.assertEqual(set(cookies), {"access_token", "refresh_token", "csrf_access_token", "csrf_refresh_token"})
        for name, attrs in cookies.items():
            with self.subTest(cookie=name):
                self.assertIn("SameSite=Lax", attrs)
                self.assertNotIn("Secure", attrs)
        self.assertIn("HttpOnly", cookies["access_token"])

    def test_cross_site_production_settings_reach_every_cookie(self):
        app = app_with(COOKIE_SAMESITE="none", JWT_COOKIE_SECURE=True, JWT_COOKIE_DOMAIN="example.org")
        for name, attrs in login_cookies(app).items():
            with self.subTest(cookie=name):
                self.assertTrue({"SameSite=None", "Secure", "Domain=example.org"} <= attrs)
        self.assertEqual((app.config["SESSION_COOKIE_SAMESITE"], app.config["SESSION_COOKIE_SECURE"]),
                         ("None", False))  # session Secure follows the class default here

    def test_strict_keeps_the_oauth_session_cookie_lax(self):
        app = app_with(COOKIE_SAMESITE="Strict")
        self.assertIn("SameSite=Strict", login_cookies(app)["access_token"])
        self.assertEqual(app.config["SESSION_COOKIE_SAMESITE"], "Lax")

    def test_none_without_secure_refuses_to_start(self):
        with self.assertRaises(RuntimeError) as err:
            check_cookie_settings({"COOKIE_SAMESITE": "None", "JWT_COOKIE_SECURE": False})
        self.assertIn("COOKIE_SECURE=true", str(err.exception))

    def test_unknown_samesite_refuses_to_start(self):
        with self.assertRaises(ValueError):
            check_cookie_settings({"COOKIE_SAMESITE": "relaxed", "JWT_COOKIE_SECURE": True})


if __name__ == "__main__":
    unittest.main()
