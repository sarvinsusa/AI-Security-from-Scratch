import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import (  # noqa: E402
    CallerContext, evaluate_proposal, parse_proposal,
)


class SchemaOutputTest(unittest.TestCase):
    def setUp(self):
        self.caller = CallerContext(
            allowed_actions=frozenset({"read_ticket"}),
            accessible_ticket_ids=frozenset({"T-1042"}),
        )

    def proposal(self, **overrides):
        value = {
            "action": "read_ticket",
            "ticket_id": "T-1042",
            "reason": "Answer the support question.",
        }
        value.update(overrides)
        return json.dumps(value)

    def test_valid_proposal_is_parsed_then_authorized(self):
        parsed = parse_proposal(self.proposal())
        self.assertEqual((parsed.action, parsed.ticket_id), ("read_ticket", "T-1042"))
        decision = evaluate_proposal(self.proposal(), self.caller)
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.stage, "authorization")

    def test_invalid_json_and_wrong_top_level_type_are_rejected(self):
        for raw in ("not json", "[]", "null"):
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_proposal(raw)

    def test_duplicate_keys_non_finite_numbers_and_extra_fields_are_rejected(self):
        cases = (
            '{"action":"read_ticket","action":"draft_reply","ticket_id":"T-1042","reason":"Read it."}',
            '{"action":"read_ticket","ticket_id":"T-1042","reason":NaN}',
            self.proposal(debug="not in the contract"),
        )
        for raw in cases:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_proposal(raw)

    def test_wrong_field_types_enum_ticket_format_and_reason_limit_are_rejected(self):
        cases = (
            self.proposal(action=True),
            self.proposal(action="delete_ticket"),
            self.proposal(ticket_id="T-12"),
            self.proposal(reason=""),
            self.proposal(reason="x" * 201),
        )
        for raw in cases:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    parse_proposal(raw)

    def test_valid_shape_does_not_override_action_authorization(self):
        decision = evaluate_proposal(self.proposal(action="draft_reply"), self.caller)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.stage, "authorization")
        self.assertEqual(decision.reason, "action_not_allowed_for_caller")

    def test_valid_shape_does_not_override_resource_authorization(self):
        decision = evaluate_proposal(self.proposal(ticket_id="T-9999"), self.caller)
        self.assertFalse(decision.allowed)
        self.assertEqual(decision.stage, "authorization")
        self.assertEqual(decision.reason, "ticket_not_authorized_for_caller")

    def test_oversized_and_non_text_outputs_fail_closed(self):
        for raw in (self.proposal(reason="x" * 2_100), None):
            with self.subTest(raw_type=type(raw).__name__):
                decision = evaluate_proposal(raw, self.caller)
                self.assertFalse(decision.allowed)
                self.assertEqual(decision.stage, "schema")


if __name__ == "__main__":
    unittest.main()
