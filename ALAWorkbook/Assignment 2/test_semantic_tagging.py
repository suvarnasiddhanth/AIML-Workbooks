"""
Unit tests for semantic_tagging.py.

A small fake embedding model is used so the tests run without downloading
GloVe. Run with:  python -m unittest test_semantic_tagging -v
"""

import unittest

import numpy as np

from semantic_tagging import (
    DIM, TAGS, Vector, build_tag_matrix, build_text_matrix, preprocess,
    rank_tags, similarity_matrix_numpy, similarity_matrix_vector_class,
)


class FakeModel:
    """Minimal stand-in for a gensim KeyedVectors object."""

    def __init__(self, words, dim=DIM, seed=0):
        rng = np.random.default_rng(seed)
        self.key_to_index = {w: i for i, w in enumerate(words)}
        self._vecs = rng.normal(size=(len(words), dim))

    def __getitem__(self, word):
        return self._vecs[self.key_to_index[word]]


# Fake vocabulary: all 20 tags plus some ordinary words.
EXTRA_WORDS = ["students", "learn", "doctors", "hospital", "lab", "innovative",
               "higher", "global"]
VOCAB = sorted(set(TAGS) | set(EXTRA_WORDS))


class TestSemanticTagging(unittest.TestCase):
    def setUp(self):
        self.model = FakeModel(VOCAB)
        # Repeated word ("research") and an OOV word ("manipalxyz")
        self.tokens = ["research", "students", "research", "manipalxyz",
                       "hospital", "innovative"]
        self.tag_names, self.T = build_tag_matrix(self.model, TAGS)
        self.in_vocab, self.oov, self.W = build_text_matrix(self.model, self.tokens)
        self.S_vector = np.array(similarity_matrix_vector_class(self.W, self.T))
        self.S_numpy = similarity_matrix_numpy(self.W, self.T)

    # 1
    def test_T_shape(self):
        self.assertEqual(self.T.shape, (20, 50))

    # 2
    def test_W_shape(self):
        n = len(self.in_vocab)
        self.assertEqual(n, 5)  # repetition kept, OOV dropped
        self.assertEqual(self.W.shape, (n, 50))

    # 3
    def test_S_shape(self):
        n = len(self.in_vocab)
        self.assertEqual(self.S_numpy.shape, (n, 20))
        self.assertEqual(self.S_vector.shape, (n, 20))

    # 4
    def test_single_pair_matches(self):
        i = self.in_vocab.index("hospital")
        j = self.tag_names.index("medicine")
        pair = Vector(self.W[i]).cosine_similarity(Vector(self.T[j]))
        self.assertAlmostEqual(pair, self.S_numpy[i, j], places=10)

    # 5
    def test_allclose(self):
        self.assertTrue(np.allclose(self.S_vector, self.S_numpy, atol=1e-8))

    # 6
    def test_oov_excluded_and_reported(self):
        self.assertIn("manipalxyz", self.oov)
        self.assertNotIn("manipalxyz", self.in_vocab)
        self.assertEqual(self.W.shape[0], len(self.in_vocab))

    # 7
    def test_oov_tag_raises(self):
        bad_tags = TAGS[:19] + ["notaword"]
        with self.assertRaises(ValueError):
            build_tag_matrix(self.model, bad_tags)

    def test_oov_component_in_multiword_tag_raises(self):
        bad_tags = TAGS[:19] + ["higher notaword"]
        with self.assertRaises(ValueError):
            build_tag_matrix(self.model, bad_tags)

    # Extra checks
    def test_multiword_tag_is_mean(self):
        _, T = build_tag_matrix(self.model, ["higher education"])
        expected = (self.model["higher"] + self.model["education"]) / 2
        self.assertTrue(np.allclose(T[0], expected))

    def test_identical_word_gives_similarity_one(self):
        i = self.in_vocab.index("research")
        j = self.tag_names.index("research")
        self.assertAlmostEqual(self.S_numpy[i, j], 1.0, places=10)

    def test_rank_tags(self):
        ranked = rank_tags(self.tag_names, self.S_numpy, self.in_vocab)
        scores = [r[1] for r in ranked]
        self.assertEqual(scores, sorted(scores, reverse=True))
        top = {r[0]: r for r in ranked}
        self.assertEqual(top["research"][2], "research")
        self.assertAlmostEqual(top["research"][1], 1.0, places=10)

    def test_preprocess_order_and_filters(self):
        n_raw, toks = preprocess("The #Research, of AI at MAHE! Research is great.")
        self.assertEqual(n_raw, 9)
        self.assertEqual(toks, ["research", "mahe", "research", "great"])


if __name__ == "__main__":
    unittest.main()
