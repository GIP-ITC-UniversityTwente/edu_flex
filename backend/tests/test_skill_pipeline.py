import unittest

from src.agent.prompts import COURSE_PROMPT_PREREQUISITE_SKILLS, PROFILE_PROMPT_SKILLS
from src.agent.tools.skill_pipeline import ProfileSkillPipeline, SkillPipeline


class RecordingLLM:
    def __init__(self, reply='{"skills": ["Python"]}'):
        self.reply = reply
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.reply


class SkillPipelineTests(unittest.TestCase):
    def test_course_prompt_carries_real_difficulty(self):
        llm = RecordingLLM()
        SkillPipeline(llm).run("Spatial Statistics", "Kriging and Moran's I.", "intermediate")
        prompt = llm.prompts[0]
        self.assertTrue(prompt.startswith(COURSE_PROMPT_PREREQUISITE_SKILLS.split("{title}")[0]))
        self.assertIn("Course difficulty:\nintermediate\n", prompt)
        self.assertNotIn("{difficulty}", prompt)

    def test_course_prompt_without_difficulty_says_not_specified(self):
        llm = RecordingLLM()
        SkillPipeline(llm).run("Spatial Statistics", "Kriging.", None)
        self.assertIn("Course difficulty:\nnot specified\n", llm.prompts[0])

    def test_profile_uses_profile_prompt(self):
        llm = RecordingLLM()
        result = ProfileSkillPipeline(llm).run("GIS Analyst", "Makes maps.")
        prompt = llm.prompts[0]
        self.assertTrue(prompt.startswith(PROFILE_PROMPT_SKILLS.split("{title}")[0]))
        self.assertIn("Occupational profile title:\nGIS Analyst\n", prompt)
        self.assertNotIn("prerequisite_skills", prompt)
        self.assertEqual(result, {"skills": ["Python"]})


if __name__ == "__main__":
    unittest.main()
