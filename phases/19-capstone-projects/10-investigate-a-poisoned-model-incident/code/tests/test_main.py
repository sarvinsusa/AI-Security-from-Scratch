import unittest
from dataclasses import replace

from main import Evidence, triage


class TriageTest(unittest.TestCase):
    row = Evidence("a", "dataset", True, False)

    def test_verified_negative_has_bounded_conclusion(self):
        self.assertEqual(triage("a", [self.row], set()), "no-indicator-in-scope")

    def test_dataset_hold_overrides_clean_evaluation(self):
        self.assertEqual(triage("a", [self.row], {"dataset"}), "hold-linked-dataset")

    def test_regression_does_not_assert_poisoning(self):
        self.assertEqual(triage("a", [replace(self.row, regression=True)], set()), "hold-regression")

    def test_absent_evaluation_is_not_clean(self):
        self.assertEqual(triage("a", [replace(self.row, regression=None)], set()), "hold-missing-evaluation")

    def test_ambiguous_missing_or_unverified_lineage(self):
        for rows in ([], [self.row, self.row], [replace(self.row, provenance_verified=False)]):
            self.assertEqual(triage("a", rows, set()), "hold-unverified-lineage")
