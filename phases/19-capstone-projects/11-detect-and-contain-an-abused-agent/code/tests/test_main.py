import unittest
from dataclasses import replace

from main import Event, assess


class ContainTest(unittest.TestCase):
    row = Event("blue", "a", "1", "denied")

    def test_repeated_delivery_does_not_raise_threshold(self):
        self.assertEqual(assess("blue", "a", [self.row] * 3), "no-rule-in-observed-window")

    def test_three_distinct_denials_trigger_investigation(self):
        rows = [replace(self.row, event_id=str(i)) for i in range(3)]
        self.assertEqual(assess("blue", "a", rows), "investigate-denials")

    def test_committed_effect_raises_isolation_request(self):
        self.assertEqual(assess("blue", "a", [replace(self.row, outcome="unauthorized-effect")]),
                         "request-isolation")

    def test_foreign_tenant_or_agent_does_not_count(self):
        other = replace(self.row, outcome="unauthorized-effect")
        self.assertEqual(assess("blue", "a", [replace(other, tenant="green"), replace(other, agent="b")]),
                         "no-rule-in-observed-window")

    def test_conflicting_identity_is_not_silently_deduplicated(self):
        with self.assertRaises(ValueError):
            assess("blue", "a", [self.row, replace(self.row, outcome="allowed")])
