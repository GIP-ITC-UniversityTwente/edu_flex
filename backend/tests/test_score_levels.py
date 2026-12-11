import unittest

from eval.score_levels import level_filter, score_run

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

    def test_level_filter_drops_two_levels_away_only(self):
        courses = [{"id": 1}, {"id": 2}, {"id": 3}, {"id": 4}]
        rank = {"1": 0, "2": 1, "3": 2}
        self.assertEqual([c["id"] for c in level_filter(courses, 0, rank, "drop")], [1, 2, 4])
        self.assertEqual([c["id"] for c in level_filter(courses, 2, rank, "drop")], [2, 3, 4])
        self.assertEqual([c["id"] for c in level_filter(courses, 1, rank, "drop")], [1, 2, 3, 4])
        self.assertEqual(level_filter(courses, None, rank), courses)

    def test_level_demote_moves_far_courses_to_the_end(self):
        courses = [{"id": 3}, {"id": 1}, {"id": 5}, {"id": 2}]
        rank = {"1": 0, "2": 1, "3": 2, "5": 2}
        self.assertEqual([c["id"] for c in level_filter(courses, 0, rank, "demote")], [1, 2, 3, 5])
        self.assertEqual(level_filter(courses, 1, rank, "demote"), courses)


if __name__ == "__main__":
    unittest.main()
