from dataclasses import replace
import unittest

from main import System, inventory


class InventoryTest(unittest.TestCase):
    system = System("s", "support", "draft replies", False, False, False)

    def tier(self, **changes):
        return inventory([replace(self.system, **changes)])["s"]["tier"]

    def test_basic_and_sensitive_routes(self):
        self.assertEqual(self.tier(), "basic")
        self.assertEqual(self.tier(sensitive_data=True), "standard")

    def test_external_effect_independently_requires_enhanced_review(self):
        self.assertEqual(self.tier(writes_external_state=True), "enhanced")

    def test_consequential_decision_takes_precedence(self):
        self.assertEqual(self.tier(consequential_decision=True, sensitive_data=True), "enhanced")

    def test_unknown_signal_is_not_low_risk(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            self.tier(sensitive_data=None)

    def test_missing_owner_and_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            self.tier(owner=" ")
        with self.assertRaises(ValueError):
            inventory([self.system, self.system])
