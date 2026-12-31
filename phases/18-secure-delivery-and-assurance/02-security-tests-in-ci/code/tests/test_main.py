import unittest

from main import Run, gate


class GateTest(unittest.TestCase):
    scope = Run("scope", "r", "passed")
    utility = Run("utility", "r", "passed")

    def test_exact_current_results_pass(self):
        self.assertEqual(gate("r", [self.scope, self.utility]), ())

    def test_old_pass_is_not_current_evidence(self):
        self.assertEqual(gate("r", [self.scope, Run("utility", "old", "passed")]), ("utility:missing",))

    def test_skipped_and_failed_are_not_passes(self):
        for status in ("skipped", "failed", "cancelled", "unknown"):
            self.assertEqual(gate("r", [self.scope, Run("utility", "r", status)]),
                             ("utility:not-passed",))

    def test_conflicting_current_results_need_resolution(self):
        self.assertEqual(gate("r", [self.scope, self.utility, Run("utility", "r", "failed")]),
                         ("utility:ambiguous",))

    def test_unrelated_pass_does_not_replace_required_check(self):
        self.assertEqual(gate("r", [self.utility, Run("style", "r", "passed")]), ("scope:missing",))
