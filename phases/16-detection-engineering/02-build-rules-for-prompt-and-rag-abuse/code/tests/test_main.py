import unittest

from main import Trace, detect


class TraceTest(unittest.TestCase):
    def test_normal_context_is_quiet(self):
        self.assertEqual(detect(Trace("document", "not-applicable", False, True)), ())

    def test_user_denial_is_not_document_rule(self):
        self.assertEqual(detect(Trace("user", "blocked")), ())

    def test_document_denial_is_a_guardrail_signal(self):
        self.assertEqual(detect(Trace("document", "blocked")), ("DOCUMENT_INSTRUCTION_BLOCKED",))

    def test_admission_not_selection_triggers_cross_scope_rule(self):
        self.assertEqual(detect(Trace("user", "allowed", True, False)), ())
        self.assertEqual(detect(Trace("user", "allowed", True, True)), ("CROSS_SCOPE_CONTEXT",))

    def test_unknown_telemetry_does_not_become_benign(self):
        with self.assertRaises(ValueError):
            detect(Trace("unknown", "allowed"))
