import unittest
from dataclasses import replace

from main import Flow, diff


class DriftTest(unittest.TestCase):
    flow = Flow("agent", "reports", "internal", "read")

    def test_unchanged_inventory(self):
        self.assertEqual(diff({self.flow}, {self.flow}), ([], []))

    def test_effect_change_replaces_flow(self):
        updated = replace(self.flow, effect="write")
        self.assertEqual(diff({self.flow}, {updated}), ([updated], [self.flow]))

    def test_data_class_change_without_new_endpoint_matters(self):
        updated = replace(self.flow, data_class="restricted")
        self.assertEqual(diff({self.flow}, {updated}), ([updated], [self.flow]))

    def test_direction_is_not_interchangeable(self):
        updated = replace(self.flow, source="reports", destination="agent")
        self.assertEqual(diff({self.flow}, {updated}), ([updated], [self.flow]))

    def test_removed_flow_can_be_reviewed_without_addition(self):
        self.assertEqual(diff({self.flow}, set()), ([], [self.flow]))
