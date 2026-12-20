import unittest

from main import (
    lower_risk_feature, normalized_text_flag, raw_text_flag, tabular_flag,
    tabular_score, validate_tabular,
)


class EvasionSystemsTest(unittest.TestCase):
    def test_unicode_compatibility_form_bypasses_raw_but_not_normalized_detector(self):
        encoded = "ＦＲＡＵＤ request"
        self.assertFalse(raw_text_flag(encoded))
        self.assertTrue(normalized_text_flag(encoded))

    def test_benign_text_control_is_not_flagged(self):
        self.assertFalse(normalized_text_flag("ordinary support request"))

    def test_feature_change_can_evade_threshold_while_remaining_in_range(self):
        original = {"amount": 0.8, "balance": 1.0, "frequency": 0.8}
        changed = lower_risk_feature(original, 0.4)
        self.assertTrue(tabular_flag(original))
        self.assertFalse(tabular_flag(changed))

    def test_infeasible_and_out_of_range_tabular_values_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "exceed"):
            validate_tabular({"amount": 0.9, "balance": 0.8, "frequency": 0.2})
        with self.assertRaisesRegex(ValueError, "between zero and one"):
            tabular_score({"amount": 2.0, "balance": 2.0, "frequency": 0.1})

    def test_invalid_text_schema_and_threshold_fail_explicitly(self):
        with self.assertRaisesRegex(ValueError, "string"):
            normalized_text_flag(None)
        with self.assertRaisesRegex(ValueError, "schema"):
            validate_tabular({"amount": 0.1})
        with self.assertRaisesRegex(ValueError, "threshold"):
            tabular_flag({"amount": 0.1, "balance": 0.2, "frequency": 0.1}, 2)

    def test_tabular_score_matches_declared_linear_model(self):
        row = {"amount": 0.5, "balance": 0.8, "frequency": 0.4}
        self.assertAlmostEqual(tabular_score(row), 0.47)


if __name__ == "__main__":
    unittest.main()
