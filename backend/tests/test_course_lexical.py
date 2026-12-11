import unittest

from src.agent.course_lexical import MIN_SIMILARITY, hybrid_order, lexical_score, similarity, trigrams


class CourseLexicalTest(unittest.TestCase):
    def test_trigrams_match_pg_trgm_show_trgm(self):
        # SELECT show_trgm('word')  ->  {"  w"," wo","ord","rd ","wor"}
        self.assertEqual(trigrams("word"), {"  w", " wo", "wor", "ord", "rd "})
        # lower-cased, non-alphanumerics split words, duplicates collapse
        self.assertEqual(trigrams("Word-word"), trigrams("word"))
        self.assertEqual(trigrams(""), set())
        self.assertEqual(trigrams("--"), set())

    def test_similarity(self):
        self.assertEqual(similarity("QGIS", "qgis"), 1.0)
        self.assertEqual(similarity("", "qgis"), 0.0)
        # 'word' vs 'two words': 4 shared of 11 distinct (pg_trgm docs: 0.36363637)
        self.assertAlmostEqual(similarity("word", "two words"), 4 / 11)

    def test_lexical_score_counts_best_match_per_skill_above_threshold(self):
        course = {"title": "Radar Remote Sensing", "skills_gained": ["SAR interferometry", "QGIS"]}
        self.assertEqual(lexical_score(course, ["QGIS"]), 1.0)
        self.assertEqual(lexical_score(course, ["Cooking"]), 0.0)
        self.assertEqual(lexical_score(course, ["QGIS", "radar remote sensing"]), 2.0)
        weak = similarity("interferometry", "SAR interferometry")
        self.assertGreaterEqual(weak, MIN_SIMILARITY)
        self.assertAlmostEqual(lexical_score(course, ["interferometry"]), weak)
        self.assertLess(similarity("ra", "QGIS"), MIN_SIMILARITY)

    def test_hybrid_order_lifts_lexical_matches_and_keeps_vector_ties(self):
        a = {"id": 1, "title": "A", "skills_gained": ["statistics"]}
        b = {"id": 2, "title": "B", "skills_gained": ["machine learning"]}
        c = {"id": 3, "title": "C", "skills_gained": ["QGIS"]}
        self.assertEqual([x["id"] for x in hybrid_order([a, b, c], ["QGIS"])], [3, 1, 2])
        # no lexical match: vector order unchanged
        self.assertEqual([x["id"] for x in hybrid_order([a, b, c], ["cooking"])], [1, 2, 3])
        self.assertEqual(hybrid_order([], ["QGIS"]), [])


if __name__ == "__main__":
    unittest.main()
