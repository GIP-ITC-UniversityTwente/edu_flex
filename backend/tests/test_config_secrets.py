"""Signing keys and true/false settings (F28): the app must not start with a missing or
public signing key, and a setting of "false" must mean false."""
import os
import unittest
from unittest.mock import patch

from src import check_signing_keys
from src.config import env_bool

GOOD = "k" * 64


class EnvBoolTests(unittest.TestCase):
    def value(self, raw, default):
        env = {} if raw is None else {"X_FLAG": raw}
        with patch.dict(os.environ, env, clear=False):
            if raw is None:
                os.environ.pop("X_FLAG", None)
            return env_bool("X_FLAG", default)

    def test_unset_or_empty_gives_the_default(self):
        for raw in (None, "", "  "):
            with self.subTest(raw=raw):
                self.assertTrue(self.value(raw, True))
                self.assertFalse(self.value(raw, False))

    def test_words(self):
        for raw in ("1", "true", "True", " YES ", "on"):
            with self.subTest(raw=raw):
                self.assertTrue(self.value(raw, False))
        for raw in ("0", "false", "False", "no", "OFF"):  # "false" was truthy before F28
            with self.subTest(raw=raw):
                self.assertFalse(self.value(raw, True))

    def test_anything_else_stops_the_app(self):
        for raw in ("ture", "2", "enabled"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.value(raw, True)


class SigningKeyTests(unittest.TestCase):
    def test_missing_keys_refuse_to_start(self):
        with self.assertRaises(RuntimeError) as err:
            check_signing_keys({"SECRET_KEY": None, "JWT_SECRET_KEY": ""})
        self.assertIn("SECRET_KEY and JWT_SECRET_KEY", str(err.exception))

    def test_one_missing_key_is_named(self):
        with self.assertRaises(RuntimeError) as err:
            check_signing_keys({"SECRET_KEY": GOOD, "JWT_SECRET_KEY": None})
        self.assertIn("Set JWT_SECRET_KEY in", str(err.exception))

    def test_public_default_refuses_to_start(self):
        with self.assertRaises(RuntimeError):
            check_signing_keys({"SECRET_KEY": "dev-secret-key", "JWT_SECRET_KEY": GOOD})

    def test_good_keys_are_kept(self):
        config = {"SECRET_KEY": GOOD, "JWT_SECRET_KEY": GOOD + "x"}
        with self.assertNoLogs(level="WARNING"):
            check_signing_keys(config)
        self.assertEqual(config, {"SECRET_KEY": GOOD, "JWT_SECRET_KEY": GOOD + "x"})

    def test_short_key_warns_without_its_value(self):
        config = {"SECRET_KEY": GOOD, "JWT_SECRET_KEY": "short-but-set"}
        with self.assertLogs(level="WARNING") as logs:
            check_signing_keys(config)
        self.assertIn("JWT_SECRET_KEY is shorter than 32 bytes", logs.output[0])
        self.assertNotIn("short-but-set", logs.output[0])

    def test_tests_get_fresh_random_keys(self):
        first = {"SECRET_KEY": None, "JWT_SECRET_KEY": "dev-secret-key"}
        second = {"SECRET_KEY": None, "JWT_SECRET_KEY": None}
        check_signing_keys(first, random_if_missing=True)
        check_signing_keys(second, random_if_missing=True)
        for key in ("SECRET_KEY", "JWT_SECRET_KEY"):
            self.assertEqual(len(first[key]), 64)
            self.assertNotEqual(first[key], second[key])
        self.assertNotEqual(first["SECRET_KEY"], first["JWT_SECRET_KEY"])


if __name__ == "__main__":
    unittest.main()
