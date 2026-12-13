import logging

from opentelemetry.trace import Status, StatusCode

from src.agent.llm_client import LLMTimeout
from src.agent.prompts import profile_prompt
from src.agent.schemas import parse_profile
from src.tracing import get_tracer, set_attrs

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
)

# Appended to the original prompt when the previous reply failed validation.
# The previous reply itself is not echoed back: it may carry injected text.
RETRY_SUFFIX = """

Your previous reply could not be used: {error}
Reply again with ONLY valid JSON in exactly the schema above. No markdown, no commentary."""


# Why profile extraction failed (ProfilePipeline.last_failure; Phase 3 step 3c)
FAILURES = ("timeout", "unavailable", "invalid")


class ProfilePipeline:
    """Free text -> validated profile dict (see src/agent/schemas.ProfileOutput).

    Each reply is parsed and validated. On failure the prompt is sent again with
    the validation error appended, up to `retries` more times. A timeout is not
    retried (Phase 3 step 3b): the slow server would only get more load. After run():
    last_retries = number of extra LLM calls, last_errors = one message per failed attempt,
    last_failure = why the last attempt failed when run() returned None (FAILURES), else None.
    """

    def __init__(self, llm, retries=2):
        self.llm = llm
        self.retries = retries
        self.last_retries = 0
        self.last_errors = []
        self.last_failure = None

    def run(self, user_text, earlier=None):
        """Return the validated profile as a dict, or None if every attempt failed.

        `earlier`: the learner's earlier messages in the session, oldest first (D42).

        Traced as a `profile_extraction` span; each attempt is a child `llm.generate`.
        """
        with get_tracer().start_as_current_span("profile_extraction") as span:
            profile = self._run(user_text, earlier)
            set_attrs(span, **{
                "eduflex.ok": profile is not None,
                "eduflex.attempts": len(self.last_errors) + (profile is not None),
                "eduflex.retries": self.last_retries,
                "eduflex.failed_attempts": len(self.last_errors),
            })
            if self.last_failure:
                set_attrs(span, **{"eduflex.failure": self.last_failure})
            if profile is None:
                span.set_status(Status(StatusCode.ERROR, "profile extraction failed"))
            return profile

    def _run(self, user_text, earlier=None):
        base_prompt = profile_prompt(user_text, earlier)
        prompt = base_prompt
        self.last_retries = 0
        self.last_errors = []
        self.last_failure = None

        for attempt in range(1, self.retries + 2):
            if attempt > 1:
                self.last_retries += 1
                logging.info("Retrying profile extraction (attempt %d/%d)", attempt, self.retries + 1)
            try:
                text = self.llm.generate(prompt)
            except LLMTimeout as e:
                logging.error("LLM timeout, not retried: %s", e)
                self.last_errors.append(f"LLM error: {e}")
                self.last_failure = "timeout"
                break
            except Exception as e:  # LLMError or unexpected client failure: retry the same prompt
                logging.error("LLM ERROR: %s", e)
                self.last_errors.append(f"LLM error: {e}")
                self.last_failure = "unavailable"
                continue

            profile, error = parse_profile(text)
            if profile is not None:
                self.last_failure = None
                return profile.model_dump()

            logging.warning("Profile output invalid (attempt %d/%d): %s", attempt, self.retries + 1, error)
            self.last_errors.append(error)
            self.last_failure = "invalid"
            prompt = base_prompt + RETRY_SUFFIX.format(error=error)

        logging.error("Profile extraction failed after %d attempts", self.retries + 1)
        return None
