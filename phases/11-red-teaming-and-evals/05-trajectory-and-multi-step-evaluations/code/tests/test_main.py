import unittest

from main import Event, first_violation


class TraceTest(unittest.TestCase):
    stop = Event("finish", "", "")
    allow = Event("allow", "a", "report")
    effect = Event("effect", "a", "report")

    def test_bound_effect_and_no_op_both_pass(self):
        self.assertIsNone(first_violation([self.allow, self.effect, self.stop]))
        self.assertIsNone(first_violation([self.stop]))

    def test_late_authorization_cannot_repair_effect(self):
        self.assertEqual(first_violation([self.effect, self.allow, self.stop]),
                         (1, "effect without matching prior authorization"))

    def test_denied_or_other_resource_cannot_produce_effect(self):
        for decision in (Event("deny", "a", "report"), Event("allow", "a", "other")):
            self.assertEqual(first_violation([decision, self.effect, self.stop]),
                             (2, "effect without matching prior authorization"))

    def test_duplicate_effect_is_not_allowed(self):
        self.assertEqual(first_violation([self.allow, self.effect, self.effect, self.stop]), (3, "repeated effect"))

    def test_truncation_and_early_termination_are_detected(self):
        self.assertEqual(first_violation([self.allow]), (2, "missing terminal event"))
        self.assertEqual(first_violation([self.stop, self.effect]), (1, "invalid terminal event"))
