from dataclasses import replace
import unittest

from main import ExceptionRecord, exception_status


class ExceptionTest(unittest.TestCase):
    record = ExceptionRecord("pilot", "review", "product", "risk", 10, "manual")

    def status(self, *, record=record, scope="pilot", now=9, waivable=("review",),
               controls=(("pilot", "review", "manual"),)):
        return exception_status(record, scope, "review", now, waivable, controls)

    def test_active_then_expires_at_boundary(self):
        self.assertEqual(self.status(), "exception active")
        self.assertEqual(self.status(now=10), "exception expired")

    def test_cannot_reuse_exception_in_other_scope(self):
        self.assertEqual(self.status(scope="production"), "scope mismatch")

    def test_nonwaivable_requirement_cannot_be_approved(self):
        self.assertEqual(self.status(waivable=()), "requirement cannot be waived")

    def test_compensating_control_needs_scoped_evidence(self):
        self.assertEqual(self.status(controls=(("other", "review", "manual"),)),
                         "compensating control not verified")

    def test_self_approval_and_blank_control_are_rejected(self):
        self.assertEqual(self.status(record=replace(self.record, approver="product")),
                         "independent approval required")
        with self.assertRaises(ValueError):
            self.status(record=replace(self.record, control=" "))
