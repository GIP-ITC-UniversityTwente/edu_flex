import logging
import re

from src.agent.llm_client import LLMTimeout
from src.agent.prompts import COURSE_PROMPT_PREREQUISITE_SKILLS, PROFILE_PROMPT_SKILLS, strip_delimiters
from src.agent.schemas import CourseSkillSuggestion, ProfileSkillSuggestion, parse_reply


logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
)


class _SuggestionPipeline:
    """Skill suggestions for a form. The reply is untrusted: it must parse as JSON and
    match `schema` (F31); keys the schema does not name are dropped, and the skill
    lists are tidied and capped. An unusable reply is retried with the same prompt."""

    schema = None

    def __init__(self, llm):
        self.llm = llm

    def generate_with_retry(self, prompt, retries=2):
        """Send a prompt to the llm with automatic retries; a validated dict or None."""
        for attempt in range(retries + 1):
            try:
                logging.info("Sending prompt to LLM...")
                response = self.llm.generate(prompt)
                logging.info("LLM responded")
                parsed, problem = parse_reply(response, self.schema)
                if parsed is not None:
                    return parsed.model_dump()
                # The reply itself is not logged: it may carry injected text
                logging.error("Unusable %s reply: %s", self.schema.__name__, problem)
            except LLMTimeout as e:  # not retried (Phase 3 step 3b)
                logging.error("LLM timeout, not retried: %s", e)
                return None
            except Exception as e:
                logging.error("LLM ERROR: %s", e)
            if attempt < retries:
                logging.info(
                    "Retrying (attempt %d/%d)...", attempt + 2, retries + 1)
        return None


def fill_prompt(template, **values):
    """Fill {name} placeholders in one pass, so user text that contains a placeholder
    (e.g. a title with "{description}") is not filled again; the tags around user
    text are stripped from each value first (F9)."""
    names = "|".join(re.escape(k) for k in values)
    return re.sub(r"\{(" + names + r")\}", lambda m: strip_delimiters(values[m.group(1)]), template)


class SkillPipeline(_SuggestionPipeline):
    schema = CourseSkillSuggestion

    def run(self, title, description, difficulty):
        # F8: fill in the real difficulty (it used to be the literal word "difficulty").
        prompt = fill_prompt(COURSE_PROMPT_PREREQUISITE_SKILLS, title=title, description=description,
                             difficulty=difficulty or "not specified")
        return self.generate_with_retry(prompt)


class ProfileSkillPipeline(_SuggestionPipeline):
    schema = ProfileSkillSuggestion

    def run(self, title, description):
        # F16: profiles use the profile prompt (it used to be the course prompt).
        prompt = fill_prompt(PROFILE_PROMPT_SKILLS, title=title, description=description)
        return self.generate_with_retry(prompt)
