from dataclasses import replace
import hashlib
import unittest

from main import Exhibit, gaps


class BundleTest(unittest.TestCase):
    data = b"report"
    exhibit = Exhibit("isolation", "r1", hashlib.sha256(data).hexdigest(), True)

    def check(self, data=data, **changes):
        return gaps({"isolation"}, "r1", {"isolation": replace(self.exhibit, **changes)}, {"isolation": data})

    def test_correct_evidence_closes_claim(self):
        self.assertEqual(self.check(), {})

    def test_altered_bytes_fail(self):
        self.assertEqual(self.check(b"other"), {"isolation": "evidence digest mismatch"})

    def test_wrong_artifact_or_claim_fails(self):
        self.assertEqual(self.check(artifact="r0"), {"isolation": "wrong claim or artifact"})
        self.assertEqual(self.check(claim="logging"), {"isolation": "wrong claim or artifact"})

    def test_failure_is_not_passing_evidence(self):
        self.assertEqual(self.check(passed=False), {"isolation": "claim not demonstrated"})

    def test_missing_evidence_blocks(self):
        self.assertEqual(self.check(None), {"isolation": "missing exhibit"})
