"""Rate limits on password login (F26): a burst limit of 5 per minute per IP, on top of
the app's default 50 per hour, which must still apply (a route's own limit replaces
the defaults unless told not to). No database: the user lookup is replaced."""
import unittest
from unittest.mock import patch

from src import tracing

BODY = {"email": "x@example.org", "password": "wrong"}


class LoginRateLimitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from src import create_app
        from src.api.auth.limiter import limiter
        with patch.object(tracing, "_initialised", True), patch("src.agent.embeddings.warm_up"):
            cls.app = create_app(random_keys_if_missing=True)
        cls.limiter = limiter

    def setUp(self):
        self._enabled = self.limiter.enabled
        self.limiter.enabled = True
        self.limiter.reset()
        self.clock = 1_000_000.0

    def tearDown(self):
        self.limiter.reset()
        self.limiter.enabled = self._enabled

    def attempts(self, n, minutes_apart=0.0):
        """n failed logins from one IP; the limiter's clock moves on between them."""
        codes = []
        with patch("src.api.auth.routes.get_user_obj_by_email", return_value=None), \
                patch("limits.storage.memory.time.time", side_effect=lambda: self.clock):
            client = self.app.test_client()
            for _ in range(n):
                codes.append(client.post("/auth/login", json=BODY).status_code)
                self.clock += minutes_apart * 60
        return codes

    def test_sixth_attempt_in_a_minute_is_refused(self):
        self.assertEqual(self.attempts(6), [401] * 5 + [429])

    def test_refusal_is_json_with_retry_after(self):
        with patch("src.api.auth.routes.get_user_obj_by_email", return_value=None):
            client = self.app.test_client()
            for _ in range(5):
                client.post("/auth/login", json=BODY)
            response = client.post("/auth/login", json=BODY)
        self.assertEqual(response.status_code, 429)
        body = response.get_json()
        self.assertEqual(body["reason"], "rate_limited")
        self.assertIn("5 per 1 minute", body["error"])
        self.assertGreater(int(response.headers["Retry-After"]), 0)

    def test_hourly_default_still_applies(self):
        # 13 s apart: never 5 within one minute, but 50 within an hour
        codes = self.attempts(52, minutes_apart=13 / 60)
        self.assertNotIn(429, codes[:50])
        self.assertEqual(codes[50:], [429, 429])


if __name__ == "__main__":
    unittest.main()
