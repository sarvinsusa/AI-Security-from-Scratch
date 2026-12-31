import unittest
from dataclasses import replace

from main import Check, Control, state


class AssuranceTest(unittest.TestCase):
    control = Control("platform", "new", 10)
    check = Check("new", 4, True)

    def test_due_tick_requires_renewal(self):
        self.assertEqual(state(self.control, self.check, 13), "current")
        self.assertEqual(state(self.control, self.check, 14), "overdue")

    def test_missing_or_stale_revision_requires_verification(self):
        for check in (None, Check("old", 13, True)):
            self.assertEqual(state(self.control, check, 13), "verification-required")

    def test_current_failure_does_not_wait_for_deadline(self):
        self.assertEqual(state(self.control, replace(self.check, passed=False), 5), "failed")

    def test_unowned_control_is_actionable(self):
        self.assertEqual(state(replace(self.control, owner=" "), self.check, 5), "unowned")

    def test_invalid_cadence_and_future_check_rejected(self):
        with self.assertRaises(ValueError):
            state(replace(self.control, cadence=0), self.check, 5)
        with self.assertRaises(ValueError):
            state(self.control, self.check, 3)
