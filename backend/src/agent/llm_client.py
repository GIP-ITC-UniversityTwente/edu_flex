"""LLM clients: one interface, two backends (hosted UTM and local Ollama).

Pick a backend with `get_llm_client()`, which reads `LLM_PROVIDER` from the
config ("hosted" by default, or "ollama"). Every call logs provider, model,
latency and token usage and is traced as an `llm.generate` span (src/tracing.py).

Each call has a time limit (Phase 3 step 3b): `timeout` seconds to read the
reply, by default per provider (DEFAULT_TIMEOUT_SECONDS) or LLM_TIMEOUT_SECONDS,
and at most CONNECT_TIMEOUT_SECONDS to connect. A timeout raises LLMTimeout.
Prompts and responses are not logged, because they can contain learner text.
"""
import logging
import re
import time
from abc import ABC, abstractmethod

import requests

from src.config import Config
from src.tracing import get_tracer, set_attrs, set_content

logger = logging.getLogger(__name__)

DEFAULT_TEMPERATURE = 0.2
# Read time limit per call, by provider. Hosted: slowest of 5,858 eval calls
# 9.1 s (p99.9 2.4 s), a 21k-character input 3.2-3.6 s (measured 2026-12-11).
# Ollama on CPU takes about 70 s per request (D12). Was 1800 s for both.
DEFAULT_TIMEOUT_SECONDS = {"hosted": 30, "ollama": 600}
CONNECT_TIMEOUT_SECONDS = 10
OLLAMA_DEFAULT_MODEL = "ministral-3:14b-instruct-2512-q4_K_M"
HOSTED_DEFAULT_MODEL = "UTM"


class LLMError(Exception):
    """Raised when an LLM request fails or times out."""


class LLMTimeout(LLMError):
    """Raised when an LLM request takes longer than the client's timeout.
    Callers do not retry it: a slow server is not helped by more calls."""


class LLMClient(ABC):
    """Common interface for all LLM backends."""

    provider = "base"

    def __init__(self, model, timeout=None):
        self.model = model
        self.timeout = float(timeout or DEFAULT_TIMEOUT_SECONDS.get(self.provider, 60))
        # Metrics of the most recent call, for callers such as the eval runner
        self.last_call = None

    def generate(self, prompt, temperature=DEFAULT_TEMPERATURE):
        """Send a prompt and return the model's text (or None if the reply is empty).

        Raises LLMError on timeout or HTTP/transport failure. Each call is one
        `llm.generate` span (gen_ai attributes; text only with TRACE_CONTENT).
        """
        with get_tracer().start_as_current_span("llm.generate") as span:
            set_attrs(span, **{
                "gen_ai.operation.name": "chat",
                "gen_ai.system": self.provider,
                "gen_ai.request.model": self.model,
                "gen_ai.request.temperature": temperature,
                "eduflex.llm_timeout_s": self.timeout,
            })
            set_content(span, "gen_ai.prompt", prompt)
            start = time.perf_counter()
            usage = {}
            text = None
            ok = False
            try:
                text, usage = self._generate(prompt, temperature)
                ok = True
                return text
            finally:
                latency_ms = (time.perf_counter() - start) * 1000
                self.last_call = {
                    "ok": ok,
                    "latency_ms": latency_ms,
                    "prompt_tokens": usage.get("prompt_tokens"),
                    "completion_tokens": usage.get("completion_tokens"),
                }
                set_attrs(span, **{
                    "gen_ai.usage.input_tokens": usage.get("prompt_tokens"),
                    "gen_ai.usage.output_tokens": usage.get("completion_tokens"),
                    "eduflex.reply_empty": ok and not text,
                })
                set_content(span, "gen_ai.completion", text)
                logger.info(
                    "LLM call provider=%s model=%s ok=%s latency_ms=%.0f "
                    "prompt_tokens=%s completion_tokens=%s",
                    self.provider, self.model, ok, latency_ms,
                    usage.get("prompt_tokens"), usage.get("completion_tokens"),
                )

    @abstractmethod
    def _generate(self, prompt, temperature):
        """Backend call. Returns (text or None, usage dict with
        prompt_tokens/completion_tokens when the backend reports them)."""

    def _post(self, url, payload, headers=None):
        try:
            response = requests.post(
                url, json=payload, headers=headers,
                timeout=(min(CONNECT_TIMEOUT_SECONDS, self.timeout), self.timeout))
            response.raise_for_status()
            return response.json()
        except requests.exceptions.Timeout:
            raise LLMTimeout(f"LLM request timed out after {self.timeout:g} s")
        except requests.exceptions.RequestException as e:
            raise LLMError(f"LLM request failed: {e}")


class HostedLLMClient(LLMClient):
    """University of Twente hosted model (OpenAI-compatible chat completions)."""

    provider = "hosted"

    def __init__(self, url, token, model=HOSTED_DEFAULT_MODEL, timeout=None):
        super().__init__(model, timeout)
        self.url = url
        self.token = token

    def build_payload(self, prompt, temperature):
        # F6: OpenAI-compatible servers read a top-level `temperature`
        # (verified: the UTM server ignored the old Ollama-style `options`).
        return {
            "messages": [{"role": "user", "content": prompt}],
            "model": self.model,
            "reasoning_effort": "none",
            "temperature": temperature,
        }

    def _generate(self, prompt, temperature):
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}",
        }
        data = self._post(self.url, self.build_payload(prompt, temperature), headers)
        if not data:
            return None, {}
        usage = data.get("usage") or {}
        content = data.get("choices")[0]["message"]["content"]
        text = re.sub(r"(?s)<think>.*?</think>\s*", "", content)
        return text, {
            "prompt_tokens": usage.get("prompt_tokens"),
            "completion_tokens": usage.get("completion_tokens"),
        }


class OllamaLLMClient(LLMClient):
    """Local Ollama server."""

    provider = "ollama"

    def __init__(self, host="http://localhost", port=11434, model=OLLAMA_DEFAULT_MODEL,
                 timeout=None):
        super().__init__(model, timeout)
        self.base_url = f"{host}:{port}"

    def build_payload(self, prompt, temperature):
        return {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "format": "json",
            "options": {"temperature": temperature},
        }

    def _generate(self, prompt, temperature):
        data = self._post(f"{self.base_url}/api/generate",
                          self.build_payload(prompt, temperature))
        if not data:
            return None, {}
        return data["response"], {
            "prompt_tokens": data.get("prompt_eval_count"),
            "completion_tokens": data.get("eval_count"),
        }

    def list_models(self):
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=180)
            response.raise_for_status()
            data = response.json()
        except requests.exceptions.Timeout:
            raise LLMError("LLM request timed out")
        except requests.exceptions.RequestException as e:
            raise LLMError(f"LLM request failed: {e}")

        if not data:
            return []
        return [
            {
                "name": mod.get("name"),
                "size": mod.get("size"),
                "modified_at": mod.get("modified_at"),
                "family": mod.get("details", {}).get("family"),
                "parameter_size": mod.get("details", {}).get("parameter_size"),
            }
            for mod in data.get("models", [])
        ]


def get_llm_client(provider=None):
    """Return the LLM client chosen by `provider` or by `Config.LLM_PROVIDER`."""
    provider = (provider or Config.LLM_PROVIDER).strip().lower()
    if provider == "hosted":
        return HostedLLMClient(url=Config.HF_URL, token=Config.HF_TOKEN,
                               timeout=Config.LLM_TIMEOUT_SECONDS)
    if provider == "ollama":
        return OllamaLLMClient(host=Config.LLM_HOST, port=Config.LLM_PORT,
                               timeout=Config.LLM_TIMEOUT_SECONDS)
    raise ValueError(
        f"Unknown LLM_PROVIDER {provider!r}; expected 'hosted' or 'ollama'")
