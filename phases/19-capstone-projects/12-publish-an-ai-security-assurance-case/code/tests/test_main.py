import unittest
from dataclasses import replace

from main import Evidence, summarize


class AssuranceTest(unittest.TestCase):
    evidence = Evidence("authorization", "bundle", 10, True)

    def test_exact_current_evidence_supports_claim(self):
        self.assertEqual(summarize("bundle", [self.evidence], set(), 9)["authorization"], "supported")

    def test_expired_or_wrong_bundle_is_gap(self):
        self.assertEqual(summarize("bundle", [self.evidence], set(), 10)["authorization"], "evidence-gap")
        self.assertEqual(summarize("other", [self.evidence], set(), 9)["authorization"], "evidence-gap")

    def test_active_defeater_takes_precedence(self):
        self.assertEqual(summarize("bundle", [self.evidence], {"authorization"}, 9)["authorization"],
                         "contested")

    def test_conflicting_or_unaccepted_evidence_does_not_support(self):
        failed = replace(self.evidence, accepted=False)
        for evidence in ([failed], [self.evidence, failed]):
            self.assertEqual(summarize("bundle", evidence, set(), 9)["authorization"], "evidence-gap")

    def test_wrong_claim_does_not_transfer_support(self):
        self.assertEqual(summarize("bundle", [self.evidence], set(), 9)["recovery"], "evidence-gap")
