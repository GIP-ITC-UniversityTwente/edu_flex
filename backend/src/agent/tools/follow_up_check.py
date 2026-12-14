"""Follow-up check (D45): a separate model call that classifies a follow-up message in a
chat session before any profile is built.

    change       builds on the earlier messages -> profile from the whole conversation
    new_request  a complete new request          -> profile from the new message alone
    no_change    greeting, thanks, off-topic ... -> no profile, no path
    injection    tries to instruct the system    -> no profile, no path (blocked)

Fails closed: when the check gives no valid answer, the caller answers with an error and
nothing reaches the profile prompt.
"""
import logging

from opentelemetry.trace import Status, StatusCode

from src.agent.llm_client import LLMTimeout
from src.agent.prompts import follow_up_check_prompt
from src.agent.schemas import parse_follow_up_check
from src.agent.tools.profile_pipeline import RETRY_SUFFIX
from src.tracing import get_tracer, set_attrs

# Categories that stop the turn before the profile prompt
BLOCKING = ("no_change", "injection")


class FollowUpCheck:
    """Follow-up text + earlier messages -> category (see module doc), or None on failure.

    Like ProfilePipeline: an invalid reply is retried with the error appended (up to
    `retries` more times); a timeout is not retried. After run(): last_failure is
    "timeout", "unavailable" or "invalid" when it returned None, else None; last_reason
    is the model's short reason (traces and eval only, never shown to learners).
    """

    def __init__(self, llm, retries=2):
        self.llm = llm
        self.retries = retries
        self.last_failure = None
        self.last_reason = ""
        self.last_errors = []

    def run(self, user_text, earlier):
        with get_tracer().start_as_current_span("follow_up_check") as span:
            category = self._run(user_text, earlier)
            set_attrs(span, **{"eduflex.ok": category is not None,
                               "eduflex.failed_attempts": len(self.last_errors)})
            if category is not None:
                set_attrs(span, **{"eduflex.category": category})
            else:
                set_attrs(span, **{"eduflex.failure": self.last_failure})
                span.set_status(Status(StatusCode.ERROR, "follow-up check failed"))
            return category

    def _run(self, user_text, earlier):
        base_prompt = follow_up_check_prompt(user_text, earlier)
        prompt = base_prompt
        self.last_failure, self.last_reason, self.last_errors = None, "", []
        for attempt in range(1, self.retries + 2):
            try:
                text = self.llm.generate(prompt)
            except LLMTimeout as e:
                logging.error("Follow-up check: LLM timeout, not retried: %s", e)
                self.last_errors.append(f"LLM error: {e}")
                self.last_failure = "timeout"
                return None
            except Exception as e:  # LLMError or unexpected client failure: retry the same prompt
                logging.error("Follow-up check: LLM error: %s", e)
                self.last_errors.append(f"LLM error: {e}")
                self.last_failure = "unavailable"
                continue
            check, error = parse_follow_up_check(text)
            if check is not None:
                self.last_failure = None
                self.last_reason = check.reason
                return check.category
            logging.warning("Follow-up check invalid (attempt %d/%d): %s", attempt, self.retries + 1, error)
            self.last_errors.append(error)
            self.last_failure = "invalid"
            prompt = base_prompt + RETRY_SUFFIX.format(error=error)
        return None
