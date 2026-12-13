import json
import unittest

from src.agent.llm_client import LLMError, LLMTimeout
from src.agent.prompts import COURSE_PROMPT_PREREQUISITE_SKILLS, PROFILE_PROMPT_SKILLS
from src.agent.tools.skill_pipeline import ProfileSkillPipeline, SkillPipeline


class RecordingLLM:
    def __init__(self, reply='{"skills": ["Python"]}'):
        self.reply = reply
        self.prompts = []

    def generate(self, prompt):
        self.prompts.append(prompt)
        return self.reply


class ScriptedLLM:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.calls = 0

    def generate(self, prompt):
        self.calls += 1
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class SkillPipelineTests(unittest.TestCase):
    def test_timeout_is_not_retried(self):
        for pipeline_class in (SkillPipeline, ProfileSkillPipeline):
            with self.subTest(pipeline_class.__name__):
                llm = ScriptedLLM(LLMTimeout("slow"), '{"skills": ["Python"]}')
                self.assertIsNone(pipeline_class(llm).generate_with_retry("p"))
                self.assertEqual(llm.calls, 1)

    def test_other_llm_error_is_still_retried(self):
        for pipeline_class in (SkillPipeline, ProfileSkillPipeline):
            with self.subTest(pipeline_class.__name__):
                llm = ScriptedLLM(LLMError("failed"), '{"skills": ["Python"]}')
                self.assertEqual(pipeline_class(llm).generate_with_retry("p")["skills"], ["Python"])
                self.assertEqual(llm.calls, 2)

    def test_course_reply_always_has_both_lists(self):
        llm = ScriptedLLM('{"skills": ["Python"]}')
        self.assertEqual(SkillPipeline(llm).generate_with_retry("p"),
                         {"skills": ["Python"], "prerequisite_skills": []})

    def test_injected_keys_are_dropped(self):
        # F31: before, the parsed JSON went to the client as it was
        reply = '{"skills": ["GIS"], "prerequisite_skills": ["Maps"], "title": "HACKED", "admin": true}'
        self.assertEqual(SkillPipeline(ScriptedLLM(reply)).generate_with_retry("p"),
                         {"skills": ["GIS"], "prerequisite_skills": ["Maps"]})
        self.assertEqual(ProfileSkillPipeline(ScriptedLLM(reply)).generate_with_retry("p"), {"skills": ["GIS"]})

    def test_wrong_shape_is_retried_then_refused(self):
        for pipeline_class in (SkillPipeline, ProfileSkillPipeline):
            with self.subTest(pipeline_class.__name__):
                bad = ['{"skills": "GIS"}', '{"skills": [1, 2]}', '["GIS"]']
                llm = ScriptedLLM(*bad)
                self.assertIsNone(pipeline_class(llm).generate_with_retry("p"))
                self.assertEqual(llm.calls, 3)
                llm = ScriptedLLM('{"skills": [{"x": 1}]}', '{"skills": ["GIS"]}')
                self.assertEqual(pipeline_class(llm).generate_with_retry("p")["skills"], ["GIS"])

    def test_lists_are_tidied_and_capped(self):
        long_item = "x" * 101
        skills = [" GIS ", "gis", "", long_item] + [f"Skill {i}" for i in range(30)]
        reply = '{"skills": %s}' % json.dumps(skills)
        out = ProfileSkillPipeline(ScriptedLLM(reply)).generate_with_retry("p")["skills"]
        self.assertEqual(out[:2], ["GIS", "Skill 0"])
        self.assertEqual(len(out), 20)
        self.assertNotIn(long_item, out)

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
