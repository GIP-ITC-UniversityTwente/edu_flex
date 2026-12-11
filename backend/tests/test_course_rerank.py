import unittest

from src.agent.course_rerank import rerank

COURSES = [{"id": i, "title": f"C{i}", "aim": "", "skills_gained": [f"s{i}"]} for i in range(5)]


class RerankTests(unittest.TestCase):
    def test_reorders_only_the_top_k_by_score_whole_target_once(self):
        seen = []

        def scorer(pairs):
            seen.extend(pairs)
            return [0.1, 0.9, 0.5][:len(pairs)]

        out = rerank(COURSES, ["GIS", "Python"], top_k=3, scorer=scorer)
        self.assertEqual([c["id"] for c in out], [1, 2, 0, 3, 4])
        self.assertEqual({q for q, _ in seen}, {"Skills: GIS, Python"})
        self.assertEqual(len(seen), 3)

    def test_ties_keep_the_vector_order(self):
        out = rerank(COURSES, ["GIS"], top_k=5, scorer=lambda pairs: [1.0] * len(pairs))
        self.assertEqual([c["id"] for c in out], [0, 1, 2, 3, 4])

    def test_no_target_or_single_course_unchanged(self):
        boom = lambda pairs: 1 / 0  # noqa: E731  must not be called
        self.assertEqual(rerank(COURSES, [], scorer=boom), COURSES)
        self.assertEqual(rerank(COURSES[:1], ["GIS"], scorer=boom), COURSES[:1])


if __name__ == "__main__":
    unittest.main()
