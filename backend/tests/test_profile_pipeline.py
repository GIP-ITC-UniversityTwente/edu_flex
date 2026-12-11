"""Unit tests for profile output validation (src/agent/schemas.py) and the
validate-and-retry loop in ProfilePipeline. A fake LLM; no network, no models."""
import json
import unittest

from src.agent.llm_client import LLMError, LLMTimeout
from src.agent.schemas import parse_profile
from src.agent.tools.profile_pipeline import ProfilePipeline

VALID = {"title": "T", "description": "D", "level": "beginner",
         "current_profile": {"skills": ["Python", "Excel"]},
         "future_profile": {"target_job": "GIS Analyst", "skills": ["GIS"]}}


class FakeLLM:
    """Returns the scripted replies in order; an Exception instance is raised instead."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def generate(self, prompt, temperature=0.2):
        self.prompts.append(prompt)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


def with_(**changes):
    d = json.loads(json.dumps(VALID))
    for path, value in changes.items():
        node = d
        keys = path.split("__")
        for k in keys[:-1]:
            node = node[k]
        if value is DELETE:
            del node[keys[-1]]
        else:
            node[keys[-1]] = value
    return json.dumps(d)


DELETE = object()


class ParseProfileTest(unittest.TestCase):

    def test_valid_reply(self):
        profile, error = parse_profile(json.dumps(VALID))
        self.assertIsNone(error)
        self.assertEqual(profile.model_dump(), VALID)

    def test_level_is_normalised(self):
        profile, error = parse_profile(with_(level=" Intermediate "))
        self.assertIsNone(error)
        self.assertEqual(profile.level, "intermediate")

    def test_unknown_or_missing_level_is_none_not_an_error(self):
        for value in ("expert", "", 3, None, ["beginner"]):
            profile, error = parse_profile(with_(level=value))
            self.assertIsNone(error, value)
            self.assertIsNone(profile.level, value)
        self.assertIsNone(parse_profile(with_(level=DELETE))[0].level)

    def test_optional_text_fields_default_to_empty(self):
        profile, _ = parse_profile(with_(title=DELETE, description=DELETE, future_profile__target_job=DELETE))
        self.assertEqual((profile.title, profile.description, profile.future_profile.target_job), ("", "", ""))

    def test_extra_keys_are_dropped(self):
        profile, _ = parse_profile(with_(confidence=0.9))
        self.assertNotIn("confidence", profile.model_dump())

    def test_skills_are_stripped_and_empty_ones_dropped(self):
        profile, _ = parse_profile(with_(current_profile__skills=[" Python ", "", "  "]))
        self.assertEqual(profile.current_profile.skills, ["Python"])

    def test_empty_skill_lists_are_valid(self):
        profile, error = parse_profile(with_(current_profile__skills=[], future_profile__skills=[]))
        self.assertIsNone(error)

    def test_errors(self):
        cases = {
            "": "empty reply",
            "not json": "not valid JSON",
            "[1, 2]": "expected a JSON object",
            with_(current_profile=DELETE): "current_profile: Field required",
            with_(future_profile__skills=DELETE): "future_profile.skills: Field required",
            with_(current_profile__skills="Python, Excel"): "current_profile.skills: Input should be a valid list",
            with_(future_profile__skills=[{"name": "GIS"}]): "future_profile.skills.0: Input should be a valid string",
            with_(current_profile__skills=None): "current_profile.skills",
            with_(title=5): "title: Input should be a valid string",
        }
        for text, expected in cases.items():
            with self.subTest(text=text[:40]):
                profile, error = parse_profile(text)
                self.assertIsNone(profile)
                self.assertIn(expected, error)


class ProfilePipelineTest(unittest.TestCase):

    def test_valid_first_reply_needs_no_retry(self):
        llm = FakeLLM(json.dumps(VALID))
        pipeline = ProfilePipeline(llm)
        self.assertEqual(pipeline.run("I know Python"), VALID)
        self.assertEqual((len(llm.prompts), pipeline.last_retries, pipeline.last_errors), (1, 0, []))
        self.assertIn("I know Python", llm.prompts[0])

    def test_retry_sends_validation_error_with_original_prompt(self):
        llm = FakeLLM(with_(current_profile__skills="Python"), json.dumps(VALID))
        pipeline = ProfilePipeline(llm)
        self.assertEqual(pipeline.run("I know Python"), VALID)
        self.assertEqual(pipeline.last_retries, 1)
        retry_prompt = llm.prompts[1]
        self.assertTrue(retry_prompt.startswith(llm.prompts[0]))
        self.assertIn("current_profile.skills: Input should be a valid list", retry_prompt)

    def test_previous_reply_is_not_echoed_in_retry(self):
        llm = FakeLLM('{"title": "PWNED", "current_profile": 1}', json.dumps(VALID))
        ProfilePipeline(llm).run("x")
        self.assertNotIn("PWNED", llm.prompts[1])

    def test_gives_up_after_retries(self):
        llm = FakeLLM("bad", "bad", "bad")
        pipeline = ProfilePipeline(llm, retries=2)
        self.assertIsNone(pipeline.run("x"))
        self.assertEqual((len(llm.prompts), pipeline.last_retries, len(pipeline.last_errors)), (3, 2, 3))

    def test_llm_exception_is_retried_with_same_prompt(self):
        llm = FakeLLM(ConnectionResetError("reset"), json.dumps(VALID))
        pipeline = ProfilePipeline(llm)
        self.assertEqual(pipeline.run("x"), VALID)
        self.assertEqual(llm.prompts[0], llm.prompts[1])
        self.assertEqual(pipeline.last_retries, 1)

    def test_timeout_is_not_retried(self):
        llm = FakeLLM(LLMTimeout("LLM request timed out after 30 s"), json.dumps(VALID))
        pipeline = ProfilePipeline(llm)
        self.assertIsNone(pipeline.run("x"))
        self.assertEqual(len(llm.prompts), 1)
        self.assertEqual(pipeline.last_retries, 0)
        self.assertEqual(pipeline.last_errors, ["LLM error: LLM request timed out after 30 s"])

    def test_timeout_after_an_invalid_reply_stops(self):
        llm = FakeLLM("not json", LLMTimeout("slow"), json.dumps(VALID))
        pipeline = ProfilePipeline(llm)
        self.assertIsNone(pipeline.run("x"))
        self.assertEqual(len(llm.prompts), 2)

    def test_other_llm_error_is_still_retried(self):
        llm = FakeLLM(LLMError("LLM request failed: 502"), json.dumps(VALID))
        self.assertEqual(ProfilePipeline(llm).run("x"), VALID)

    def test_last_failure_names_the_last_failed_attempt(self):
        cases = {
            "timeout": FakeLLM(LLMTimeout("slow")),
            "unavailable": FakeLLM(LLMError("refused"), LLMError("refused"), LLMError("refused")),
            "invalid": FakeLLM("x", "y", "z"),
            "invalid after an error": FakeLLM(LLMError("refused"), "y", "z"),
        }
        expected = {"timeout": "timeout", "unavailable": "unavailable",
                    "invalid": "invalid", "invalid after an error": "invalid"}
        for name, llm in cases.items():
            with self.subTest(name):
                pipeline = ProfilePipeline(llm)
                self.assertIsNone(pipeline.run("x"))
                self.assertEqual(pipeline.last_failure, expected[name])

    def test_success_after_failures_clears_last_failure(self):
        pipeline = ProfilePipeline(FakeLLM(LLMError("refused"), json.dumps(VALID)))
        self.assertEqual(pipeline.run("x"), VALID)
        self.assertIsNone(pipeline.last_failure)

    def test_empty_reply_is_retried(self):
        llm = FakeLLM(None, json.dumps(VALID))
        self.assertEqual(ProfilePipeline(llm).run("x"), VALID)


if __name__ == "__main__":
    unittest.main()
