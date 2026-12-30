import unittest
from dataclasses import replace

from main import Drill, review


class RestoreTest(unittest.TestCase):
    drill = Drill("bundle-7", 3, 15, 30, True)

    def test_targets_are_inclusive(self):
        self.assertEqual(review("bundle-7", 3, self.drill), "eligible")

    def test_evidence_is_for_exact_bundle_and_schema(self):
        self.assertEqual(review("bundle-8", 3, self.drill), "wrong-bundle")
        self.assertEqual(review("bundle-7", 4, self.drill), "schema-mismatch")

    def test_age_controls_recovery_point(self):
        for age in (-1, 16):
            self.assertEqual(review("bundle-7", 3, replace(self.drill, age_minutes=age)), "recovery-point")

    def test_duration_controls_recovery_time(self):
        self.assertEqual(review("bundle-7", 3, replace(self.drill, restore_minutes=31)), "recovery-time")

    def test_valid_timings_do_not_override_failed_smoke_check(self):
        self.assertEqual(review("bundle-7", 3, replace(self.drill, smoke_passed=False)), "smoke-failed")
