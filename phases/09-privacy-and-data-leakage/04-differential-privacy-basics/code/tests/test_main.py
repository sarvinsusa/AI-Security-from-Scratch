import math
import unittest

from main import Budget, EPSILON, estimate


class RandomizedResponseTest(unittest.TestCase):
    def test_exhaustive_coin_outcomes_match_epsilon_for_both_outputs(self):
        for outcome in (False, True):
            counts = [sum(Budget(1, lambda n, i=i: i).release(bit) == outcome for i in range(4))
                      for bit in (False, True)]
            self.assertEqual(math.log(max(counts) / min(counts)), EPSILON)

    def test_budget_rejects_before_sampling_again(self):
        draws = []
        budget = Budget(1, lambda n: draws.append(n) or 0)
        self.assertTrue(budget.release(True))
        with self.assertRaisesRegex(RuntimeError, "exhausted"):
            budget.release(True)
        self.assertEqual(draws, [4])

    def test_invalid_input_does_not_consume_budget(self):
        budget = Budget(1)
        with self.assertRaises(ValueError):
            budget.release(1)
        self.assertEqual(budget.used, 0)

    def test_estimator_inverts_expected_report_rate(self):
        self.assertEqual(estimate([True] * 5 + [False] * 3), .75)

    def test_empty_or_nonboolean_reports_are_rejected(self):
        for reports in ([], [0]):
            with self.assertRaises(ValueError):
                estimate(reports)
