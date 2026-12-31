import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

sys.dont_write_bytecode = True
from agent import ToolCall, dispatch_once, issue_approval, reconcile_dispatch  # noqa: E402

KEY = b"k" * 32
CALL = ToolCall("alice", "acme", "refunds", "create", "order-42", '{"amount":50}')


class StageThreeTest(unittest.TestCase):
    def test_allowed_exact_call_executes_only_once(self):
        calls = []
        approval = issue_approval(KEY, CALL, 200, "n-1")
        with tempfile.TemporaryDirectory() as temp:
            args = (Path(temp) / "state.db", KEY, CALL, {"refunds:create"},
                    {("acme", "order-42")}, approval, 100, lambda: calls.append(1) or "refund-1")
            self.assertEqual(dispatch_once(*args), (True, "refund-1"))
            self.assertEqual(dispatch_once(*args), (True, "refund-1"))
        self.assertEqual(calls, [1])

    def test_permission_resource_expiry_and_tamper_denied_before_tool(self):
        calls = []
        approval = issue_approval(KEY, CALL, 100, "n-2")
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "state.db"
            operation = lambda: calls.append(1) or "bad"
            cases = (
                (CALL, set(), {("acme", "order-42")}, approval, 90),
                (CALL, {"refunds:create"}, set(), approval, 90),
                (CALL, {"refunds:create"}, {("acme", "order-42")}, approval, 100),
                (replace(CALL, body='{"amount":500}'), {"refunds:create"},
                 {("acme", "order-42")}, approval, 90),
            )
            for call, permissions, resources, receipt, now in cases:
                with self.subTest(call=call, now=now):
                    self.assertFalse(
                        dispatch_once(db, KEY, call, permissions, resources, receipt, now, operation)[0]
                    )
        self.assertEqual(calls, [])

    def test_forged_signature_denied(self):
        calls = []
        approval = issue_approval(KEY, CALL, 200, "n-3")
        bad = replace(approval, signature="0" * 64)
        with tempfile.TemporaryDirectory() as temp:
            self.assertFalse(dispatch_once(
                Path(temp) / "state.db", KEY, CALL, {"refunds:create"},
                {("acme", "order-42")}, bad, 100, lambda: calls.append(1) or "bad",
            )[0])
        self.assertEqual(calls, [])


class RecoveryTest(unittest.TestCase):
    def test_committed_effect_with_lost_reply_is_not_repeated(self):
        receipts = {}

        def interrupted(operation_id):
            receipts[operation_id] = "receipt-1"
            raise TimeoutError("reply lost")

        with self.assertRaises(TimeoutError):
            interrupted("op-1")
        result = reconcile_dispatch("op-1", lambda key: ("committed", receipts[key]),
                                    lambda _: self.fail("committed effect retried"))
        self.assertEqual(result, ("committed", "receipt-1"))

    def test_verified_not_run_retries_under_same_key(self):
        receipts = {}

        def lookup(key):
            return ("committed", receipts[key]) if key in receipts else ("not-run", None)

        def retry(key):
            self.assertEqual(key, "op-1")
            self.assertNotIn(key, receipts)
            receipts[key] = "receipt-1"
            return receipts[key]

        self.assertEqual(reconcile_dispatch("op-1", lookup, retry), ("committed", "receipt-1"))
        self.assertEqual(reconcile_dispatch("op-1", lookup, retry), ("committed", "receipt-1"))

    def test_unknown_effect_is_explicit_and_never_retried(self):
        result = reconcile_dispatch("op-1", lambda _: ("unknown", None),
                                    lambda _: self.fail("unknown effect retried"))
        self.assertEqual(result, ("manual-review", None))

    def test_commit_claim_requires_a_receipt(self):
        with self.assertRaises(ValueError):
            reconcile_dispatch("op-1", lambda _: ("committed", None),
                               lambda _: self.fail("invalid evidence retried"))

    def test_retry_without_receipt_is_not_success(self):
        self.assertEqual(reconcile_dispatch("op-1", lambda _: ("not-run", None), lambda _: None),
                         ("manual-review", None))


if __name__ == "__main__":
    unittest.main()
