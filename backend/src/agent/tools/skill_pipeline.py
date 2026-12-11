import json
import logging

from src.agent.llm_client import LLMTimeout
from src.agent.prompts import COURSE_PROMPT_PREREQUISITE_SKILLS, PROFILE_PROMPT_SKILLS


logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
)


class SkillPipeline:

    def __init__(self, llm):
        self.llm = llm

    def safe_json_loads(self, text):
        """
        Safely parse a JSON string returned by the llm
        """
        if not text:
            return
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            logging.error("JSON ERROR: %s", e)
            logging.error("RAW RESPONSE:\n%s", text[:500])
            return None

    def generate_with_retry(self, prompt, retries=2):
        """
        Send a prompt to the llm with automatic retries
        """
        for attempt in range(retries + 1):
            try:
                logging.info("Sending prompt to LLM...")
                response = self.llm.generate(prompt)
                logging.info("LLM responded")
                parsed = self.safe_json_loads(response)
                if parsed is not None and isinstance(parsed, dict):
                    return parsed
            except LLMTimeout as e:  # not retried (Phase 3 step 3b)
                logging.error("LLM timeout, not retried: %s", e)
                return None
            except Exception as e:
                logging.error("LLM ERROR: %s", e)
            if attempt < retries:
                logging.info(
                    "Retrying (attempt %d/%d)...", attempt + 2, retries + 1)
        return None

    def run(self, title, description, difficulty):
        # F8: fill in the real difficulty (it used to be the literal word "difficulty").
        prompt = COURSE_PROMPT_PREREQUISITE_SKILLS.replace(
            "{title}", title).replace("{description}", description).replace(
            "{difficulty}", difficulty or "not specified")
        response = self.generate_with_retry(prompt)
        return response


class ProfileSkillPipeline:

    def __init__(self, llm):
        self.llm = llm

    def safe_json_loads(self, text):
        """
        Safely parse a JSON string returned by the llm
        """
        if not text:
            return
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            logging.error("JSON ERROR: %s", e)
            logging.error("RAW RESPONSE:\n%s", text[:500])
            return None

    def generate_with_retry(self, prompt, retries=2):
        """
        Send a prompt to the llm with automatic retries
        """
        for attempt in range(retries + 1):
            try:
                logging.info("Sending prompt to LLM...")
                response = self.llm.generate(prompt)
                logging.info("LLM responded")
                parsed = self.safe_json_loads(response)
                if parsed is not None and isinstance(parsed, dict):
                    return parsed
            except LLMTimeout as e:  # not retried (Phase 3 step 3b)
                logging.error("LLM timeout, not retried: %s", e)
                return None
            except Exception as e:
                logging.error("LLM ERROR: %s", e)
            if attempt < retries:
                logging.info(
                    "Retrying (attempt %d/%d)...", attempt + 2, retries + 1)
        return None

    def run(self, title, description):
        # F16: profiles use the profile prompt (it used to be the course prompt).
        prompt = PROFILE_PROMPT_SKILLS.replace(
            "{title}", title).replace("{description}", description)
        response = self.generate_with_retry(prompt)
        return response
