import json
import unittest

from main import AuditLog


class AuditTest(unittest.TestCase):
    def test_both_policy_outcomes_can_be_recorded(self):
        log = AuditLog(200)
        log.append("evt-1", "allow", "verified")
        log.append("evt-2", "deny", "policy")
        self.assertEqual([json.loads(line)["decision"] for line in log.snapshot().splitlines()], ["allow", "deny"])

    def test_exact_budget_includes_newline(self):
        log = AuditLog(54)
        log.append("evt-1", "allow", "verified")
        self.assertTrue(log.snapshot().endswith(b"\n"))
        self.assertEqual((log.used_bytes, len(log.snapshot())), (54, 54))
        with self.assertRaises(BufferError):
            AuditLog(log.used_bytes - 1).append("evt-1", "allow", "verified")

    def test_overflow_preserves_previous_evidence(self):
        log = AuditLog(100)
        log.append("evt-1", "allow", "verified")
        before = log.snapshot()
        with self.assertRaises(BufferError):
            log.append("evt-2", "deny", "budget")
        self.assertEqual((log.snapshot(), log.used_bytes), (before, len(before)))

    def test_free_text_and_unbounded_ids_are_rejected(self):
        log = AuditLog(200)
        for event in (("evt-1", "deny", "raw message"), ("evt-1234567890", "deny", "policy")):
            with self.assertRaises(ValueError):
                log.append(*event)
        self.assertEqual(log.snapshot(), b"")

    def test_reason_must_match_outcome(self):
        with self.assertRaises(ValueError):
            AuditLog(200).append("evt-1", "allow", "budget")
