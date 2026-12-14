"""Follow-up suite helpers in eval/run_eval.py (D42): input text and the two extra metrics."""
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from eval import run_eval
from eval.stats import FOLLOWUP_METRICS, METRICS

CASES = Path(run_eval.EVAL_DIR) / "followup_cases.jsonl"


class FakeModel:
    """Same word -> same unit vector; different words -> orthogonal, so 'same skill' means equal text."""

    def __init__(self):
        self.ids = {}

    def encode(self, texts):
        rows = []
        for t in texts:
            i = self.ids.setdefault(t.lower(), len(self.ids))
            v = np.zeros(64)
            v[i] = 1.0
            rows.append(v)
        return np.array(rows)


class FollowupHelpersTest(unittest.TestCase):
    def setUp(self):
        p = patch.object(run_eval, "get_embedding_model", return_value=FakeModel())
        p.start()
        self.addCleanup(p.stop)

    def test_learner_input_last_is_the_follow_up(self):
        case = {"turns": ["I'm a hydrologist."], "description": "Only radar, please."}
        self.assertEqual(run_eval.learner_input(case), "Only radar, please.")
        with self.assertRaises(ValueError):
            run_eval.learner_input(case, "other")

    def test_earlier_turns_only_in_prompt_mode(self):
        case = {"turns": ["I'm a hydrologist."], "description": "Only radar, please."}
        self.assertIsNone(run_eval.earlier_turns(case))
        self.assertEqual(run_eval.earlier_turns(case, "prompt"), ["I'm a hydrologist."])
        self.assertIsNone(run_eval.earlier_turns({"description": "x"}, "prompt") or None)

    def test_search_text_is_the_conversation_only_in_conversation_mode(self):  # D45
        case = {"turns": ["I'm a hydrologist."], "description": "hello"}
        self.assertEqual(run_eval.search_text(case), "hello")
        self.assertEqual(run_eval.search_text(case, "prompt"), "hello")
        self.assertEqual(run_eval.search_text(case, "conversation"), "I'm a hydrologist.\nhello")
        self.assertEqual(run_eval.earlier_turns(case, "conversation"), ["I'm a hydrologist."])

    def test_context_recall_counts_current_and_target(self):
        case = {"turns": ["x"], "context_skills": ["Hydrology", "Python", "GIS", "Flood Mapping"]}
        s = run_eval.followup_scores(case, ["Python"], ["Flood Mapping", "Radar"])
        self.assertEqual(s["context_recall"], 0.5)
        self.assertEqual(s["carryover"], 0.0)

    def test_no_context_skills_gives_none(self):
        s = run_eval.followup_scores({"turns": ["x"], "context_skills": []}, ["Python"], [])
        self.assertIsNone(s["context_recall"])

    def test_carryover_counts_dropped_skills_still_present(self):
        case = {"turns": ["x"], "context_skills": [], "forbidden_carryover": ["Hydrology", "Python"]}
        s = run_eval.followup_scores(case, ["Hydrology", "Geology"], ["Python"])
        self.assertEqual(s["carryover"], 2.0)

    def test_score_output_adds_followup_metrics_only_for_turn_cases(self):
        base = {"expected_current_skills": ["Python"], "expected_target_skills": ["GIS"],
                "acceptable_courses": [], "must_not_include": []}
        profile = {"title": "t", "description": "d", "level": "beginner"}
        args = (profile, ["Python"], ["GIS"], [], {"skills_missing": []}, {}, 5)
        single = run_eval.score_output(base, *args)
        self.assertNotIn("context_recall", single)
        follow = run_eval.score_output({**base, "turns": ["x"], "context_skills": ["Python"]}, *args)
        self.assertEqual(follow["context_recall"], 1.0)
        self.assertEqual(follow["carryover"], 0.0)

    def test_followup_metric_keys_are_new(self):
        self.assertFalse({k for k, _, _ in FOLLOWUP_METRICS} & {k for k, _, _ in METRICS})


class FollowupCasesFileTest(unittest.TestCase):
    def test_cases_are_well_formed(self):
        cases = [json.loads(line) for line in CASES.read_text(encoding="utf-8").splitlines() if line.strip()]
        self.assertEqual(len(cases), 28)
        self.assertEqual(len({c["id"] for c in cases}), len(cases))
        for c in cases:
            self.assertTrue(c["turns"] and all(isinstance(t, str) and t for t in c["turns"]), c["id"])
            for key in ("description", "expected_current_skills", "expected_target_skills",
                        "context_skills", "acceptable_courses", "must_not_include"):
                self.assertIn(key, c, c["id"])


if __name__ == "__main__":
    unittest.main()
