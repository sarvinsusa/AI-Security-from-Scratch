from dataclasses import replace
import unittest

from main import Flow, review


FLOW = Flow("generation", "model", "redacted", "answer", 0, "model-team", "redaction-test")
CHECKS = {"redaction-test": True}


class ReviewTest(unittest.TestCase):
    def test_approved_flow_passes(self):
        self.assertEqual(review([FLOW], {"generation"}, CHECKS), [])

    def test_wrong_purpose_or_class_is_unapproved(self):
        for flow in (replace(FLOW, purpose="training"), replace(FLOW, data_class="raw")):
            self.assertEqual(review([flow], {"generation"}, CHECKS), ["generation: unapproved data flow"])

    def test_retention_is_destination_specific(self):
        self.assertEqual(review([replace(FLOW, retention_days=1)], set(), CHECKS),
                         ["generation: retention outside policy"])

    def test_missing_flow_and_failed_evidence_are_visible(self):
        self.assertEqual(review([FLOW], {"generation", "trace"}, {"redaction-test": False}),
                         ["generation: missing passing evidence", "trace: missing flow"])

    def test_duplicate_flow_is_ambiguous(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            review([FLOW, FLOW], set(), CHECKS)

    def test_whitespace_owner_does_not_pass(self):
        self.assertEqual(review([replace(FLOW, owner=" ")], set(), CHECKS),
                         ["generation: missing owner"])
