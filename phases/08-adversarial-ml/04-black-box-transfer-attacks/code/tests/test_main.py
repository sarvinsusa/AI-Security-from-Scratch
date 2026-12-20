import unittest

from main import (
    LabelOracle, collect_labels, fit_surrogate, surrogate_fgsm, target_label,
)


class TransferAttackTest(unittest.TestCase):
    def setUp(self):
        self.oracle = LabelOracle(budget=30)
        self.points = [(x, y) for x in (-2.0, -1.0, 0.0, 1.0, 2.0)
                       for y in (-2.0, -1.0, 0.0, 1.0, 2.0)]
        self.queries = collect_labels(self.oracle, self.points)
        self.surrogate = fit_surrogate(self.queries)

    def test_label_only_queries_fit_a_surrogate_with_bounded_budget(self):
        self.assertEqual(self.oracle.queries, len(self.points))
        self.assertTrue(all(label in (0, 1) for _x, label in self.queries))

    def test_surrogate_perturbation_transfers_to_synthetic_target(self):
        original, label = (-0.2, -0.2), 0
        attacked = surrogate_fgsm(*self.surrogate, original, label, eps=0.3)
        self.assertEqual(target_label(original), 0)
        self.assertEqual(target_label(attacked), 1)

    def test_attack_respects_linf_bound(self):
        original = (-0.2, -0.2)
        attacked = surrogate_fgsm(*self.surrogate, original, 0, eps=0.3)
        self.assertLessEqual(max(abs(a - b) for a, b in zip(original, attacked)), 0.3 + 1e-12)

    def test_query_budget_blocks_excess_oracle_access(self):
        oracle = LabelOracle(budget=1)
        oracle.query((0.0, 0.0))
        with self.assertRaisesRegex(RuntimeError, "budget exhausted"):
            oracle.query((1.0, 1.0))

    def test_clean_control_prediction_is_preserved(self):
        benign = (1.0, 1.0)
        label = target_label(benign)
        attacked = surrogate_fgsm(*self.surrogate, benign, label, eps=0.1)
        self.assertEqual(target_label(attacked), label)

    def test_invalid_queries_and_training_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "two features"):
            self.oracle.query((1.0,))
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            fit_surrogate([])


if __name__ == "__main__":
    unittest.main()
