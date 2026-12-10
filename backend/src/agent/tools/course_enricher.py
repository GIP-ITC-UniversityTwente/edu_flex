import json
import math
from datetime import datetime
from src.agent.prompts import COURSE_PROMPT, COURSE_PROMPT_SKILLS
from src.agent.tools.post_processor import post_process
import logging

logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
)


class CourseEnricher:

    def __init__(self, llm):
        self.llm = llm

    def is_no_requirement(self, req):
        """
        Check if a course has no skill prerequisites.
        """
        if not req or not req.strip():
            return True

        req = req.lower().strip()

        no_req_phrases = [
            "no requirement",
            "no specific requirement",
            "no prerequisites",
            "no specific prerequisites",
            "no formal requirement",
            "no skills are needed",
            "no specific skills"
        ]

        return any(p in req for p in no_req_phrases)

    def clean_text(self, text):
        """
        Normalize input:
        - Convert None -> ""
        - Handle NaN values from datasets
        """
        if text is None:
            return ""
        if isinstance(text, float) and math.isnan(text):
            return ""
        return str(text)

    def safe_json_loads(self, text):
        """
        Safely parse a JSON string returned by the LLM
        """
        if not text:
            return None
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            logging.error("JSON ERROR: %s", e)
            logging.error("RAW RESPONSE:\n%s", text[:500])
            return None

    def generate_with_retry(self, prompt, expected_key, retries=3):
        """
        Send a prompt to the LLM with retry logic
        """
        for attempt in range(retries + 1):
            try:
                logging.info("Sending prompt to LLM...")
                response = self.llm.generate(prompt)
                logging.info("LLM responded")
                parsed = self.safe_json_loads(response)

                # Ensure response is a dict with expected structure
                if parsed is not None and isinstance(parsed, dict):
                    if expected_key in parsed:
                        return parsed
                    else:
                        logging.error(
                            "Wrong keys in response: %s, expected '%s', retrying...", list(parsed.keys()), expected_key)
                else:
                    logging.error(
                        "Invalid response on attempt %d, retrying...", attempt + 1)
            except Exception as e:
                logging.error("LLM ERROR: %s", e)
            if attempt < retries:
                logging.info(
                    "Retrying (attempt %d/%d)...", attempt + 2, retries + 1)
        return None

    def enrich(self, course):
        # Clean allinput fields
        title = self.clean_text(course.get("title") or "")
        requirements = self.clean_text(course.get("requirements") or "")
        content = self.clean_text(course.get("content") or "")
        aim = self.clean_text(course.get("aim") or "")
        credits = self.clean_text(course.get("credits") or "")
        course_code = self.clean_text(course.get("course_code") or "")
        internal_id = self.clean_text(course.get("internal_id") or "")

        # Extract prerequisite skills
        if self.is_no_requirement(requirements):
            # Skip LLM call if no prerequisite detected
            groups = []
            skills_gained = []
        else:
            prompt = COURSE_PROMPT
            prompt = prompt.replace("{title}", title)
            prompt = prompt.replace("{requirements}", requirements)
            extracted = self.generate_with_retry(prompt, "prerequisite_groups")
            if isinstance(extracted, dict):
                groups = extracted.get("prerequisite_groups", [])
            else:
                groups = []
            skills_gained = []

        # Extracted skills gained
        if content.strip() or aim.strip():
            skills_prompt = COURSE_PROMPT_SKILLS
            skills_prompt = skills_prompt.replace("{title}", title)
            skills_prompt = skills_prompt.replace("{content}", content)
            skills_prompt = skills_prompt.replace("{aim}", aim)
            extracted = self.generate_with_retry(
                skills_prompt, "skills_gained")
            if isinstance(extracted, dict):
                skills_gained = extracted.get("skills_gained", [])
            else:
                skills_gained = []

        now = datetime.now()
        if now.month > 9:
            academic_year = now.year
        else:
            academic_year = now.year - 1

        url = course.get(
            "url", f"https://utwente.osiris-student.nl/onderwijscatalogus/extern/cursus?cursuscode={course_code}&collegejaar={academic_year}")

        # Construct result
        result = {
            "course_code": course_code,
            "internal_id": internal_id,
            "title": title,
            "credits": credits,
            "prerequisite_skills": groups,
            "skills_gained": skills_gained,
            "content": content,
            "aim": aim,
            "url": url
        }

        # Normalize output
        result = post_process(result)

        return result
