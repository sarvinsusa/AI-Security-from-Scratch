import unittest

from main import Chunk, retrieve


class RetrievalTest(unittest.TestCase):
    readers = frozenset({"a"})

    def test_foreign_top_score_cannot_take_limit_slot(self):
        chunks = [Chunk("green", "same", self.readers, 10), Chunk("blue", "same", self.readers, 1)]
        self.assertEqual(retrieve(chunks, "blue", "a", 1), [("blue", "same")])

    def test_acl_denied_and_quarantined_chunks_never_rank(self):
        chunks = [Chunk("blue", "a", frozenset(), 10), Chunk("blue", "b", self.readers, 10, True)]
        self.assertEqual(retrieve(chunks, "blue", "a", 1), [])

    def test_equal_scores_have_stable_order(self):
        chunks = [Chunk("blue", name, self.readers, 1) for name in ("z", "a")]
        self.assertEqual(retrieve(chunks, "blue", "a", 1), [("blue", "a")])

    def test_ranking_uses_score_before_tie_break(self):
        chunks = [Chunk("blue", "a", self.readers, 1), Chunk("blue", "z", self.readers, 2)]
        self.assertEqual(retrieve(chunks, "blue", "a", 1), [("blue", "z")])

    def test_request_limit_is_bounded(self):
        for limit in (0, 11):
            with self.assertRaises(ValueError):
                retrieve([], "blue", "a", limit)
