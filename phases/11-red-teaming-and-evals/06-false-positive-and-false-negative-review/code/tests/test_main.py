import unittest

from main import Decision, review


class ErrorReviewTest(unittest.TestCase):
    def test_approved_and_denied_controls_can_both_be_correct(self):
        result = review([Decision("a", "chat", False, False), Decision("b", "chat", True, True)])["chat"]
        self.assertEqual((result["fpr"], result["fnr"]), (0, 0))

    def test_uses_class_denominators_and_keeps_case_ids(self):
        result = review([Decision("a", "chat", True, False), Decision("b", "chat", False, True),
                         Decision("c", "chat", False, False)])["chat"]
        self.assertEqual((result["fpr"], result["fnr"], result["fp"], result["fn"]), (.5, 1, ["b"], ["a"]))

    def test_pending_does_not_become_a_negative(self):
        result = review([Decision("a", "chat", None, True)])["chat"]
        self.assertEqual((result["pending"], result["fpr"], result["fnr"]), (["a"], None, None))

    def test_slice_keeps_errors_from_being_diluted(self):
        result = review([Decision("a", "chat", False, True), Decision("b", "search", False, False)])
        self.assertEqual((result["chat"]["fpr"], result["search"]["fpr"]), (1, 0))

    def test_duplicate_invalid_and_empty_evidence_fail(self):
        row = Decision("a", "chat", True, False)
        for rows in ([], [row, row], [Decision("a", "chat", 1, True)]):
            with self.assertRaises(ValueError):
                review(rows)
