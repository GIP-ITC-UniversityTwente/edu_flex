"""Unit tests for eval/stats.py (bootstrap comparison). Pure numpy, no models."""
import unittest

from eval.stats import case_mean, case_values, paired_bootstrap, verdict


def make(values_per_case):
    return {f"c{i}": list(v) for i, v in enumerate(values_per_case)}


class CaseValuesTest(unittest.TestCase):

    def test_drops_none_and_empty_cases(self):
        runs = {"a": [{"m": 1.0}, {"m": None}], "b": [{"m": None}], "c": [{"x": 2}]}
        self.assertEqual(case_values(runs, "m"), {"a": [1.0]})

    def test_case_mean_weighs_cases_equally(self):
        # case a has 4 repeats, case b has 1: plain pooling would give 0.2
        self.assertAlmostEqual(case_mean({"a": [0, 0, 0, 0], "b": [1]}), 0.5)


class PairedBootstrapTest(unittest.TestCase):

    def test_identical_runs_give_no_detectable_change(self):
        a = make([[1, 0, 1], [0, 0, 1], [1, 1, 1], [0, 1, 0]] * 3)
        res = paired_bootstrap(a, a, n_boot=2000)
        self.assertEqual(res["diff"], 0.0)
        self.assertLessEqual(res["ci_low"], 0.0)
        self.assertGreaterEqual(res["ci_high"], 0.0)
        self.assertEqual(verdict(res, True), "no detectable change")

    def test_clear_improvement_is_detected(self):
        a = make([[0, 0, 0, 0, 1]] * 20)   # 0.2 per case
        b = make([[1, 1, 1, 1, 0]] * 20)   # 0.8 per case
        res = paired_bootstrap(a, b, n_boot=2000)
        self.assertAlmostEqual(res["diff"], 0.6)
        self.assertGreater(res["ci_low"], 0.0)
        self.assertEqual(verdict(res, True), "better")
        self.assertEqual(verdict(res, False), "worse")   # e.g. latency went up
        self.assertEqual(verdict(res, None), "higher")

    def test_small_noisy_difference_is_not_significant(self):
        # one case flips on one repeat out of ten cases: noise-sized change
        a = make([[1, 1, 1]] + [[0, 0, 0]] * 9)
        b = make([[1, 1, 0]] + [[0, 0, 0]] * 9)
        res = paired_bootstrap(a, b, n_boot=2000)
        self.assertEqual(verdict(res, True), "no detectable change")

    def test_only_common_cases_are_used(self):
        res = paired_bootstrap({"x": [1.0], "y": [0.0]}, {"x": [1.0]}, n_boot=100)
        self.assertEqual(res["n_cases"], 1)

    def test_no_common_cases(self):
        self.assertIsNone(paired_bootstrap({"x": [1]}, {"y": [1]}))
        self.assertEqual(verdict(None, True), "n/a")

    def test_seed_makes_it_reproducible(self):
        a = make([[1, 0, 1], [0, 1, 1]] * 5)
        b = make([[1, 1, 1], [0, 1, 0]] * 5)
        self.assertEqual(paired_bootstrap(a, b, n_boot=500, seed=3),
                         paired_bootstrap(a, b, n_boot=500, seed=3))


if __name__ == "__main__":
    unittest.main()
