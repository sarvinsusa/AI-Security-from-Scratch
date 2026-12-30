import unittest

from main import check


class AnomalyTest(unittest.TestCase):
    def test_at_threshold_is_accepted_but_next_unit_flags(self):
        history = [98, 99, 100, 101, 102]
        self.assertEqual(check(history, 110, min_delta=10, ceiling=200), "within_baseline")
        self.assertEqual(check(history, 111, min_delta=10, ceiling=200), "unusual")

    def test_historical_outlier_does_not_hide_spike(self):
        self.assertEqual(check([10, 10, 11, 12, 90], 20, min_delta=3, ceiling=100), "unusual")

    def test_zero_mad_uses_floor(self):
        self.assertEqual(check([5] * 5, 6, min_delta=2, ceiling=100), "within_baseline")

    def test_ceiling_applies_even_before_learning_baseline(self):
        self.assertEqual(check([], 101, min_delta=2, ceiling=100), "ceiling_exceeded")
        self.assertEqual(check([], 100, min_delta=2, ceiling=100), "insufficient_history")

    def test_invalid_measurements_are_not_treated_as_zero(self):
        for value in (-1, True, 1.5):
            with self.assertRaises(ValueError):
                check([], value, min_delta=2, ceiling=100)
