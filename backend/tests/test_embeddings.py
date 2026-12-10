import unittest

import numpy as np

from src.agent import embeddings
from src.agent.tools.skill_normalizer import SkillNormalizer


class EmbeddingsTests(unittest.TestCase):
    def test_model_is_shared(self):
        self.assertIs(embeddings.get_embedding_model(), embeddings.get_embedding_model())
        self.assertIs(SkillNormalizer().model, embeddings.get_embedding_model())

    def test_encode_matches_model_and_is_cached(self):
        texts = ["Spatial analysis", "Python programming"]
        direct = embeddings.get_embedding_model().encode(texts)
        first = embeddings.encode(texts)
        self.assertTrue(np.array_equal(first, direct))
        self.assertIs(embeddings.encode(list(texts)), first)

    def test_uncached_encode_matches_model_and_is_fresh(self):
        texts = ["Hydrology", "GIS"]
        direct = embeddings.get_embedding_model().encode(texts)
        first = embeddings.encode(texts, cache=False)
        self.assertTrue(np.array_equal(first, direct))
        self.assertIsNot(embeddings.encode(texts, cache=False), first)

    def test_cached_result_is_read_only(self):
        result = embeddings.encode(["Remote sensing"])
        with self.assertRaises(ValueError):
            result[0, 0] = 1.0


if __name__ == "__main__":
    unittest.main()
