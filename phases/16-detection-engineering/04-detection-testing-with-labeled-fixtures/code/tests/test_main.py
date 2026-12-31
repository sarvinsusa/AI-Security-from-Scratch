import unittest

from main import Case, compare


class FixtureTest(unittest.TestCase):
    cases = [Case("signal", frozenset({"R"})), Case("control", frozenset())]

    def test_positive_and_negative_controls_match(self):
        self.assertEqual(compare(self.cases, {"signal": frozenset({"R"}), "control": frozenset()}), {})

    def test_miss_and_false_alert_are_reported(self):
        result = compare(self.cases, {"signal": frozenset(), "control": frozenset({"R"})})
        self.assertEqual(result, {"signal": ("missing:R",), "control": ("unexpected:R",)})

    def test_rule_substitution_is_not_a_pass(self):
        result = compare([self.cases[0]], {"signal": frozenset({"OTHER"})})
        self.assertEqual(result, {"signal": ("missing:R", "unexpected:OTHER")})

    def test_missing_or_extra_result_is_not_a_negative_control(self):
        for observed in ({}, {"signal": frozenset(), "control": frozenset(), "other": frozenset()}):
            with self.assertRaises(ValueError):
                compare(self.cases, observed)

    def test_duplicate_fixture_is_rejected(self):
        with self.assertRaises(ValueError):
            compare([self.cases[0]] * 2, {"signal": frozenset({"R"})})
