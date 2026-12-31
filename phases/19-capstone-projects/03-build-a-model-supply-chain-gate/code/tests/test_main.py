import unittest
from dataclasses import replace
from hashlib import sha256

from main import Release, gate


class ReleaseTest(unittest.TestCase):
    body = b"model"
    release = Release(sha256(body).hexdigest(), "approved-builder", True, True)

    def test_exact_approved_bytes_pass(self):
        self.assertEqual(gate(self.body, self.release, {self.release}, set()), "eligible")

    def test_different_bytes_are_denied(self):
        self.assertEqual(gate(b"other", self.release, {self.release}, set()), "digest-mismatch")

    def test_revocation_overrides_approval(self):
        self.assertEqual(gate(self.body, self.release, {self.release}, {self.release.digest}), "revoked")

    def test_untrusted_claim_or_builder_is_denied(self):
        other = replace(self.release, builder="untrusted")
        self.assertEqual(gate(self.body, other, {other}, set()), "unverified-provenance")
        self.assertEqual(gate(self.body, self.release, set(), set()), "unverified-provenance")

    def test_both_inventory_and_evaluation_required(self):
        for changes in ({"inventory": False}, {"evaluation_passed": False}):
            release = replace(self.release, **changes)
            self.assertEqual(gate(self.body, release, {release}, set()), "missing-release-evidence")
