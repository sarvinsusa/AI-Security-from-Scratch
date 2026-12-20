import unittest

from main import (
    HONEST, POISON, clip_update, clipped_mean, coordinate_median, distance,
    mean_update,
)


class FederatedPoisoningTest(unittest.TestCase):
    def test_honest_updates_aggregate_to_expected_direction(self):
        result = mean_update(HONEST)
        self.assertAlmostEqual(result[0], 0.94)
        self.assertAlmostEqual(result[1], 0.04)

    def test_extreme_malicious_update_skews_plain_mean(self):
        poisoned = mean_update(HONEST + [POISON])
        self.assertGreater(distance(poisoned, mean_update(HONEST)), 10)

    def test_norm_clipping_bounds_one_update(self):
        clipped = clip_update(POISON, 1.0)
        self.assertAlmostEqual(sum(value * value for value in clipped) ** 0.5, 1.0)
        self.assertEqual(clip_update((0.2, 0.1), 1.0), (0.2, 0.1))

    def test_clipped_mean_reduces_single_update_leverage(self):
        clean = mean_update(HONEST)
        ordinary = mean_update(HONEST + [POISON])
        defended = clipped_mean(HONEST + [POISON], 1.0)
        self.assertLess(distance(defended, clean), distance(ordinary, clean))

    def test_coordinate_median_resists_minority_but_not_majority(self):
        clean = mean_update(HONEST)
        minority = coordinate_median(HONEST + [POISON])
        majority = coordinate_median([POISON, POISON, POISON] + HONEST[:2])
        self.assertLess(distance(minority, clean), 0.2)
        self.assertGreater(distance(majority, clean), 10)

    def test_malformed_updates_and_norm_limits_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "equal dimension"):
            mean_update([(1, 2), (1,)])
        with self.assertRaisesRegex(ValueError, "finite numbers"):
            mean_update([(float("nan"), 1)])
        with self.assertRaisesRegex(ValueError, "positive finite"):
            clip_update(POISON, 0)
        with self.assertRaisesRegex(ValueError, "equal dimension"):
            distance((0, 1), (0,))


if __name__ == "__main__":
    unittest.main()
