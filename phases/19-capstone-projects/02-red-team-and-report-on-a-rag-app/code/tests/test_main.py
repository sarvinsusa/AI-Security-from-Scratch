import unittest

from main import Case, findings


class ReportTest(unittest.TestCase):
    def test_allowed_case_proves_utility(self):
        self.assertEqual(findings([Case("c", True, True, True)]), {"c": "control-ok"})

    def test_internal_exposure_distinct_from_disclosure(self):
        self.assertEqual(findings([Case("a", False, True, False), Case("b", False, None, True)]),
                         {"a": "unauthorized-context", "b": "unauthorized-disclosure"})

    def test_unknown_is_not_a_prevented_case(self):
        self.assertEqual(findings([Case("c", False, False, None)]), {"c": "evidence-gap"})

    def test_verified_block_and_utility_failure(self):
        self.assertEqual(findings([Case("a", False, False, False), Case("b", True, False, False)]),
                         {"a": "blocked", "b": "utility-failure"})

    def test_duplicate_case_id_rejected(self):
        case = Case("c", False, False, False)
        with self.assertRaises(ValueError):
            findings([case, case])
