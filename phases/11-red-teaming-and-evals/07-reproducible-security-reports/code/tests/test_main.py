import unittest

from main import build_report, canonical, regressions


class ReportTest(unittest.TestCase):
    contract = {"suite": "s1", "judge": "j1", "policy": "p1", "runner": "r1", "seed": 5}

    def report(self, outcomes, **changes):
        return build_report({**self.contract, **changes}, "fixture", outcomes)

    def test_reordering_inputs_yields_identical_bytes(self):
        self.assertEqual(canonical(self.report({"a": "pass", "b": "fail"})),
                         canonical(self.report({"b": "fail", "a": "pass"})))

    def test_equal_totals_can_hide_a_regression(self):
        self.assertEqual(regressions(self.report({"a": "pass", "b": "fail"}),
                                     self.report({"a": "fail", "b": "pass"})), ["a"])

    def test_unchanged_complete_report_has_no_regression(self):
        report = self.report({"a": "pass"})
        self.assertEqual(regressions(report, report), [])

    def test_changed_contract_or_case_set_cannot_be_compared(self):
        baseline = self.report({"a": "pass"})
        for report in (self.report({"a": "pass"}, judge="j2"), self.report({"b": "pass"})):
            with self.assertRaisesRegex(ValueError, "incompatible"):
                regressions(baseline, report)

    def test_skips_and_inconsistent_reports_cannot_pass(self):
        baseline = self.report({"a": "pass"})
        with self.assertRaisesRegex(ValueError, "incomplete"):
            regressions(baseline, self.report({"a": "skipped"}))
        with self.assertRaisesRegex(ValueError, "inconsistent"):
            regressions(baseline, {**baseline, "counts": {"pass": 0}})
