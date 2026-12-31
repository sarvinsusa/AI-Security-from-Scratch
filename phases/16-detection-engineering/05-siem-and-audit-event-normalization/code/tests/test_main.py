import unittest

from main import Audit, normalize


class AuditTest(unittest.TestCase):
    row = {"id": "evt-1", "tenant": "blue", "seconds": 12, "decision": "reject"}

    def test_normalizes_seconds_and_gateway_outcome(self):
        self.assertEqual(normalize("gateway-v1", self.row),
                         Audit("gateway-v1", "evt-1", "blue", 12000, "deny"))

    def test_tool_ids_are_source_scoped_and_time_stays_in_milliseconds(self):
        event = normalize("tool-v1", {"event": "evt-1", "org": "blue", "millis": 12, "status": "allowed"})
        self.assertEqual(event, Audit("tool-v1", "evt-1", "blue", 12, "allow"))

    def test_unexpected_fields_rejected(self):
        with self.assertRaisesRegex(ValueError, "unexpected"):
            normalize("gateway-v1", self.row | {"prompt": "private"})

    def test_unrecognized_decision_is_not_an_allow(self):
        with self.assertRaisesRegex(ValueError, "outcome"):
            normalize("gateway-v1", self.row | {"decision": "retry"})

    def test_clock_and_identifier_validation(self):
        for key, value, reason in (("seconds", True, "time"), ("seconds", 2**63, "time"),
                                   ("tenant", "a" * 41, "identifier")):
            with self.subTest(key=key, value=value), self.assertRaisesRegex(ValueError, reason):
                normalize("gateway-v1", self.row | {key: value})
