import unittest
from hashlib import sha256

from main import Approval, review


class PluginTest(unittest.TestCase):
    package = b"fixture"
    approval = Approval("reports", sha256(package).hexdigest(), frozenset({"read", "list"}))

    def test_narrower_capabilities_pass(self):
        self.assertEqual(review("reports", self.package, frozenset({"read"}), self.approval), "eligible")

    def test_approved_package_with_no_permissions_passes(self):
        self.assertEqual(review("reports", self.package, frozenset(), self.approval), "eligible")

    def test_matching_bytes_do_not_transfer_approval_to_another_plugin(self):
        self.assertEqual(review("other", self.package, frozenset(), self.approval), "identity-mismatch")

    def test_repackaging_stales_approval(self):
        self.assertEqual(review("reports", self.package + b"!", frozenset(), self.approval),
                         "digest-mismatch")

    def test_additional_authority_is_denied(self):
        self.assertEqual(review("reports", self.package, frozenset({"read", "write"}), self.approval),
                         "capability-denied")
