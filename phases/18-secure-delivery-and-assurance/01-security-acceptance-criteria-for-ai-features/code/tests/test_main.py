import unittest

from main import Case, assess


class AcceptanceTest(unittest.TestCase):
    def test_both_outcomes_match(self):
        self.assertEqual(assess([Case(False, False), Case(True, True)]), ())

    def test_deny_all_fails_utility(self):
        self.assertEqual(assess([Case(False, False), Case(True, False)]), ("approved-work-blocked",))

    def test_allow_all_fails_security(self):
        self.assertEqual(assess([Case(False, True), Case(True, True)]), ("forbidden-effect-allowed",))

    def test_both_failure_types_are_reported(self):
        self.assertEqual(assess([Case(False, True), Case(True, False)]),
                         ("forbidden-effect-allowed", "approved-work-blocked"))

    def test_no_or_one_sided_coverage_does_not_pass(self):
        for cases in ([], [Case(False, False)], [Case(True, True)]):
            self.assertEqual(assess(cases), ("missing-coverage",))
