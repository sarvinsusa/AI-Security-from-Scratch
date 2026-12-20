import unittest

from main import (
    EmbeddingIndex, Principal, VectorRecord, build_demo_index, cosine,
    infer_membership, validate_vector,
)


class EmbeddingLeakageTest(unittest.TestCase):
    def setUp(self):
        self.index = build_demo_index()

    def test_unscoped_similarity_scores_enable_synthetic_membership_guess(self):
        scores = self.index.exposed_scores((1, 0, 0))
        self.assertTrue(infer_membership(scores, threshold=0.98))
        self.assertTrue(any(tenant == "tenant-a" for _score, _doc, tenant in scores))

    def test_scoped_search_returns_only_authorized_tenant_and_groups(self):
        results = self.index.search(Principal("tenant-a", frozenset({"public"})), (1, 0, 0))
        self.assertEqual(results, ("record-c",))
        self.assertNotIn("record-a", results)
        allowed = self.index.search(Principal("tenant-a", frozenset({"private"})), (1, 0, 0))
        self.assertEqual(allowed, ("record-a",))

    def test_similarity_math_rejects_bad_vectors(self):
        self.assertAlmostEqual(cosine((1, 0), (1, 0)), 1.0)
        with self.assertRaisesRegex(ValueError, "same dimension"):
            cosine((1, 0), (1, 0, 0))
        with self.assertRaisesRegex(ValueError, "zero vector"):
            validate_vector((0, 0))
        with self.assertRaisesRegex(ValueError, "finite numbers"):
            validate_vector((float("nan"), 1))

    def test_index_rejects_mixed_dimensions_and_duplicate_tenant_ids(self):
        with self.assertRaisesRegex(ValueError, "same dimension"):
            EmbeddingIndex((
                VectorRecord("a", "t", frozenset({"g"}), (1, 0), "x"),
                VectorRecord("b", "t", frozenset({"g"}), (1, 0, 0), "y"),
            ))
        with self.assertRaisesRegex(ValueError, "unique within a tenant"):
            EmbeddingIndex((
                VectorRecord("a", "t", frozenset({"g"}), (1, 0), "x"),
                VectorRecord("a", "t", frozenset({"h"}), (0, 1), "y"),
            ))

    def test_invalid_identity_threshold_and_result_limit_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "trusted principal"):
            self.index.search(None, (1, 0, 0))
        with self.assertRaisesRegex(ValueError, "positive integer"):
            self.index.search(Principal("tenant-a", frozenset({"private"})), (1, 0, 0), k=True)
        with self.assertRaisesRegex(ValueError, "between zero and one"):
            infer_membership((), threshold=1.5)


if __name__ == "__main__":
    unittest.main()
