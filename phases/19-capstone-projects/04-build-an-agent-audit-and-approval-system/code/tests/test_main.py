import unittest
from dataclasses import replace

from main import Approval, Call, decide


class ApprovalTest(unittest.TestCase):
    def setUp(self):
        self.call = Call("agent", "r7", "publish")
        self.pending = {"id": Approval(self.call, "reviewer", 10)}

    def test_valid_receipt_is_consumed(self):
        self.assertEqual(decide("id", self.call, 9, self.pending)["result"], "authorized")
        self.assertEqual(decide("id", self.call, 9, self.pending)["result"], "missing-or-used")

    def test_wrong_target_preserves_receipt(self):
        self.assertEqual(decide("id", replace(self.call, target="r8"), 9, self.pending)["result"], "wrong-scope")
        self.assertIn("id", self.pending)

    def test_expiration_is_exclusive(self):
        self.assertEqual(decide("id", self.call, 10, self.pending)["result"], "expired")

    def test_self_approval_denied(self):
        self.pending["id"] = Approval(self.call, "agent", 10)
        self.assertEqual(decide("id", self.call, 9, self.pending)["result"], "independent-review-required")

    def test_result_does_not_echo_principal_target_or_receipt(self):
        self.assertEqual(decide("id", self.call, 9, self.pending), {"action": "publish", "result": "authorized"})

    def test_unknown_effect_is_not_echoed(self):
        self.assertEqual(decide("id", replace(self.call, action="private text"), 9, self.pending),
                         {"action": "unknown", "result": "unsupported-effect"})
        self.assertIn("id", self.pending)
