import unittest

from eval.score_levels import score_run

LEVELS = {"Intro": 0, "Core": 1, "Expert": 2}


class ScoreLevelsTests(unittest.TestCase):
    def test_beginner_learner(self):
        s = score_run(["Expert", "Intro", "Core", "Unknown"], 0, LEVELS)
        self.assertAlmostEqual(s["level_mismatch"], 1 / 3)
        self.assertAlmostEqual(s["too_hard"], 2 / 3)
        self.assertEqual(s["too_easy"], 0.0)
        self.assertEqual(s["first_too_hard"], 1.0)

    def test_advanced_learner(self):
        s = score_run(["Intro", "Expert"], 2, LEVELS)
        self.assertEqual(s["level_mismatch"], 0.5)
        self.assertEqual(s["too_easy"], 0.5)
        self.assertEqual(s["first_too_hard"], 0.0)

    def test_not_scored(self):
        self.assertIsNone(score_run(["Intro"], None, LEVELS)["too_hard"])
        self.assertIsNone(score_run([], 1, LEVELS)["level_mismatch"])
        self.assertIsNone(score_run(["Unknown"], 1, LEVELS)["too_easy"])


if __name__ == "__main__":
    unittest.main()
