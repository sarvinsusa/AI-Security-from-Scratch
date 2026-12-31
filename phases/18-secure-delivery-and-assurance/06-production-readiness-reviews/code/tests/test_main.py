import unittest
from dataclasses import replace

from main import Evidence, review


class ReadinessTest(unittest.TestCase):
    evidence = [Evidence(control, "new", "team", 0, 10, True)
                for control in ("on-call", "recovery", "telemetry")]

    def test_complete_current_evidence(self):
        self.assertEqual(review("new", self.evidence, 9), ())

    def test_expiration_is_exclusive(self):
        self.assertEqual(review("new", self.evidence, 10), ("on-call", "recovery", "telemetry"))

    def test_stale_bundle_cannot_satisfy_recovery(self):
        items = self.evidence[:1] + [replace(self.evidence[1], bundle="old")] + self.evidence[2:]
        self.assertEqual(review("new", items, 9), ("recovery",))

    def test_failed_or_unowned_evidence_is_incomplete(self):
        items = [replace(self.evidence[0], owner=" "), replace(self.evidence[1], passed=False),
                 self.evidence[2]]
        self.assertEqual(review("new", items, 9), ("on-call", "recovery"))

    def test_future_evidence_not_ready(self):
        self.assertEqual(review("new", [replace(item, issued=9) for item in self.evidence], 8),
                         ("on-call", "recovery", "telemetry"))
