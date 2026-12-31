import unittest

from main import assess


class BaselineTest(unittest.TestCase):
    def test_equal_to_threshold_is_not_above(self):
        self.assertEqual(assess((2,) * 5, 4), "within-baseline")

    def test_outlier_does_not_raise_the_threshold(self):
        self.assertEqual(assess((2, 2, 2, 2, 200), 5), "above-baseline")

    def test_spread_changes_threshold(self):
        history = (1, 3, 5, 7, 9)
        self.assertEqual(assess(history, 11), "within-baseline")
        self.assertEqual(assess(history, 12), "above-baseline")

    def test_sparse_history_is_not_a_normal_verdict(self):
        self.assertEqual(assess((2,) * 4, 5), "insufficient-history")

    def test_negative_counts_are_invalid(self):
        with self.assertRaises(ValueError):
            assess((-1,), 0)
