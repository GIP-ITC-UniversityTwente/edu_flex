"""Unit tests for src/agent/llm_client.py. No network: `requests` is mocked.

Run from backend/:  python -m unittest discover -s tests -v

The payload tests pin the exact request bodies the pre-refactor client sent,
so the refactor is shown not to change what the models receive.
"""
import unittest
from unittest import mock

import requests

from src.agent import llm_client
from src.agent.llm_client import (
    HostedLLMClient, LLMError, LLMTimeout, OllamaLLMClient, get_llm_client)
from src.config import Config


def fake_response(json_data):
    resp = mock.Mock()
    resp.json.return_value = json_data
    resp.raise_for_status.return_value = None
    return resp


HOSTED_REPLY = {
    "choices": [{"message": {"content": "<think>hidden</think>\n{\"ok\": true}"}}],
    "usage": {"prompt_tokens": 36, "completion_tokens": 29},
}
OLLAMA_REPLY = {"response": "{\"ok\": true}", "prompt_eval_count": 40, "eval_count": 12}


class HostedClientTest(unittest.TestCase):

    def setUp(self):
        self.client = HostedLLMClient(url="https://llm.example/v1/chat", token="t0k")

    def test_payload_sends_top_level_temperature(self):
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(HOSTED_REPLY)) as post:
            self.client.generate("hello")
        args, kwargs = post.call_args
        self.assertEqual(args[0], "https://llm.example/v1/chat")
        self.assertEqual(kwargs["json"], {
            "messages": [{"role": "user", "content": "hello"}],
            "model": "UTM",
            "reasoning_effort": "none",
            "temperature": 0.2,
        })
        self.assertEqual(kwargs["headers"], {
            "Content-Type": "application/json",
            "Authorization": "Bearer t0k",
        })
        self.assertEqual(kwargs["timeout"], (10, 30.0))  # connect, read (Phase 3 step 3b)

    def test_strips_think_block(self):
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(HOSTED_REPLY)):
            self.assertEqual(self.client.generate("hello"), "{\"ok\": true}")

    def test_logs_latency_and_tokens(self):
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(HOSTED_REPLY)), \
                self.assertLogs(llm_client.logger, level="INFO") as logs:
            self.client.generate("hello")
        line = logs.output[0]
        for part in ("provider=hosted", "model=UTM", "ok=True", "latency_ms=",
                     "prompt_tokens=36", "completion_tokens=29"):
            self.assertIn(part, line)
        self.assertNotIn("hello", line)  # prompts are not logged
        self.assertEqual(self.client.last_call["prompt_tokens"], 36)
        self.assertEqual(self.client.last_call["completion_tokens"], 29)
        self.assertTrue(self.client.last_call["ok"])

    def test_timeout_raises_llm_error_and_logs_failure(self):
        with mock.patch.object(llm_client.requests, "post",
                               side_effect=requests.exceptions.Timeout()), \
                self.assertLogs(llm_client.logger, level="INFO") as logs:
            with self.assertRaises(LLMError):
                self.client.generate("hello")
        self.assertIn("ok=False", logs.output[0])

    def test_timeout_is_an_llm_timeout_naming_the_limit(self):
        with mock.patch.object(llm_client.requests, "post",
                               side_effect=requests.exceptions.ReadTimeout()):
            with self.assertRaisesRegex(LLMTimeout, "after 30 s"):
                self.client.generate("hello")
        self.assertTrue(issubclass(LLMTimeout, LLMError))

    def test_connection_error_is_an_llm_error_not_a_timeout(self):
        with mock.patch.object(llm_client.requests, "post",
                               side_effect=requests.exceptions.ConnectionError("refused")):
            with self.assertRaises(LLMError) as ctx:
                self.client.generate("hello")
        self.assertNotIsInstance(ctx.exception, LLMTimeout)

    def test_explicit_timeout_and_short_connect(self):
        client = HostedLLMClient(url="u", token="t", timeout=5)
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(HOSTED_REPLY)) as post:
            client.generate("hello")
        self.assertEqual(post.call_args.kwargs["timeout"], (5, 5.0))

    def test_llm_error_is_still_an_exception(self):
        # Pipelines catch `Exception`; LLMError must keep being caught there.
        self.assertTrue(issubclass(LLMError, Exception))


class OllamaClientTest(unittest.TestCase):

    def setUp(self):
        self.client = OllamaLLMClient(host="http://localhost", port=11434)

    def test_payload_and_url_match_pre_refactor_request(self):
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(OLLAMA_REPLY)) as post:
            text = self.client.generate("hello")
        args, kwargs = post.call_args
        self.assertEqual(args[0], "http://localhost:11434/api/generate")
        self.assertEqual(kwargs["json"], {
            "model": "ministral-3:14b-instruct-2512-q4_K_M",
            "prompt": "hello",
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.2},
        })
        self.assertEqual(text, "{\"ok\": true}")

    def test_ollama_default_timeout_is_longer(self):
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(OLLAMA_REPLY)) as post:
            self.client.generate("hello")
        self.assertEqual(post.call_args.kwargs["timeout"], (10, 600.0))

    def test_factory_passes_configured_timeout(self):
        for provider in ("hosted", "ollama"):
            with self.subTest(provider), mock.patch.object(Config, "LLM_TIMEOUT_SECONDS", 12.5):
                self.assertEqual(get_llm_client(provider).timeout, 12.5)
            with self.subTest(provider + " default"), mock.patch.object(Config, "LLM_TIMEOUT_SECONDS", None):
                self.assertEqual(get_llm_client(provider).timeout,
                                 llm_client.DEFAULT_TIMEOUT_SECONDS[provider])

    def test_usage_maps_ollama_counters(self):
        with mock.patch.object(llm_client.requests, "post",
                               return_value=fake_response(OLLAMA_REPLY)), \
                self.assertLogs(llm_client.logger, level="INFO") as logs:
            self.client.generate("hello")
        self.assertIn("prompt_tokens=40", logs.output[0])
        self.assertIn("completion_tokens=12", logs.output[0])

    def test_list_models_uses_port_not_host(self):
        # F5: /models used to build "http://localhost:http://localhost".
        with mock.patch.object(llm_client.requests, "get",
                               return_value=fake_response({"models": []})) as get:
            self.assertEqual(self.client.list_models(), [])
        self.assertEqual(get.call_args[0][0], "http://localhost:11434/api/tags")


class FactoryTest(unittest.TestCase):

    def test_default_provider_is_hosted(self):
        with mock.patch.object(llm_client.Config, "LLM_PROVIDER", "hosted"):
            self.assertIsInstance(get_llm_client(), HostedLLMClient)

    def test_ollama_provider(self):
        self.assertIsInstance(get_llm_client("Ollama "), OllamaLLMClient)

    def test_unknown_provider_raises(self):
        with self.assertRaises(ValueError):
            get_llm_client("openai")


if __name__ == "__main__":
    unittest.main()
