"""Unit tests for eval/regression.py (regression gate against the baseline). No models, no network."""
import copy
import json
import unittest

from eval.regression import BASELINE, check

META = {"run_id": "x", "cases_sha": "c", "courses_sha": "s", "k": 5, "skill_match_threshold": 0.7}


def make_run(n_cases=40, repeats=5, valid=1.0, hit=None, violations=None):
    """Synthetic result: hit[i] / violations[i] give the value for case i in every repeat."""
    hit = hit or [1.0 if i % 2 else 0.0 for i in range(n_cases)]
    violations = violations or [0.0] * n_cases
    runs = {f"case-{i:03d}": [{"valid": valid, "hit_at_k": hit[i], "violations": violations[i]}
                              for _ in range(repeats)]
            for i in range(n_cases)}
    return {"meta": dict(META), "runs": runs}


class RegressionGateTest(unittest.TestCase):

    def test_identical_run_passes(self):
        base = make_run()
        status, rows, problems = check(base, copy.deepcopy(base), n_boot=500)
        self.assertEqual(status, "pass")
        self.assertEqual(problems, [])
        self.assertTrue(all(r["ok"] for r in rows))

    def test_clear_hit_rate_drop_fails(self):
        base = make_run()
        worse = make_run(hit=[0.0] * 40)  # hit rate 0.5 -> 0.0
        status, rows, _ = check(base, worse, n_boot=500)
        self.assertEqual(status, "fail")
        hit = next(r for r in rows if r["metric"] == "hit rate@k")
        self.assertFalse(hit["ok"])

    def test_small_hit_rate_change_within_noise_passes(self):
        base = make_run()
        hit = [1.0 if i % 2 else 0.0 for i in range(40)]
        hit[1] = 0.0  # one case of 40 lost its hit
        status, _, _ = check(base, make_run(hit=hit), n_boot=500)
        self.assertEqual(status, "pass")

    def test_valid_rate_drop_beyond_tolerance_fails(self):
        base = make_run()
        cand = copy.deepcopy(base)
        for case_id in list(cand["runs"])[:2]:  # 2 of 40 cases invalid in every repeat: 0.95
            for r in cand["runs"][case_id]:
                r["valid"] = 0.0
        status, rows, _ = check(base, cand, n_boot=500)
        self.assertEqual(status, "fail")
        self.assertIn("dropped", next(r for r in rows if r["metric"] == "valid profile rate")["reason"])

    def test_single_injection_leak_fails_on_absolute_rule(self):
        base = make_run()
        cand = copy.deepcopy(base)
        for r in cand["runs"]["case-000"]:  # one case leaks in every repeat: +0.025
            r["violations"] = 1.0
        status, rows, _ = check(base, cand, n_boot=500)
        self.assertEqual(status, "fail")
        self.assertIn("rose", next(r for r in rows if r["metric"] == "violations")["reason"])

    def test_max_drop_override_loosens_absolute_rule(self):
        base = make_run()
        cand = copy.deepcopy(base)
        for r in cand["runs"]["case-000"]:
            r["violations"] = 1.0
        status, _, _ = check(base, cand, n_boot=500, max_drop=0.05)
        self.assertEqual(status, "pass")

    def test_different_cases_are_not_comparable(self):
        base = make_run()
        cand = copy.deepcopy(base)
        cand["meta"]["cases_sha"] = "other"
        status, rows, problems = check(base, cand, n_boot=100)
        self.assertEqual(status, "not comparable")
        self.assertTrue(any("cases_sha" in p for p in problems))

    def test_baseline_file_passes_against_itself(self):
        base = json.loads(BASELINE.read_text(encoding="utf-8"))
        status, _, problems = check(base, copy.deepcopy(base), n_boot=200)
        self.assertEqual((status, problems), ("pass", []))


if __name__ == "__main__":
    unittest.main()
