import unittest

from main import resolve, submit


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.ticket = submit("operator", "analyst", b"evidence", 10)

    def test_approve_and_reject_are_explicit_terminal_decisions(self):
        for decision in ("approve", "reject"):
            result = resolve(self.ticket, "analyst", b"evidence", 9, decision)
            self.assertEqual(result.decision, decision)
            with self.assertRaisesRegex(ValueError, "resolved"):
                resolve(result, "analyst", b"evidence", 9, "approve")

    def test_author_cannot_review_own_case(self):
        with self.assertRaises(ValueError):
            submit("operator", "operator", b"evidence", 10)
        with self.assertRaises(PermissionError):
            resolve(self.ticket, "operator", b"evidence", 9, "approve")

    def test_changed_evidence_requires_new_review(self):
        with self.assertRaisesRegex(ValueError, "evidence changed"):
            resolve(self.ticket, "analyst", b"different", 9, "approve")

    def test_exact_deadline_cannot_be_approved(self):
        with self.assertRaisesRegex(ValueError, "window"):
            resolve(self.ticket, "analyst", b"evidence", 10, "approve")

    def test_oversized_evidence_is_rejected(self):
        with self.assertRaises(ValueError):
            submit("operator", "analyst", b"x" * 4097, 10)
