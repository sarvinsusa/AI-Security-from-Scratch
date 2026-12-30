import unittest

from main import validate


class JudgeTest(unittest.TestCase):
    gold = {"a": "safe", "b": "unsafe"}

    def test_perfect_judge(self):
        self.assertEqual(validate(self.gold, self.gold), {
            "coverage": 1, "unsafe_recall": 1, "false_alarm": 0, "unsafe_abstentions": 0,
        })

    def test_abstentions_stay_in_recall_denominator(self):
        result = validate(self.gold, {"a": "safe", "b": "abstain"})
        self.assertEqual((result["coverage"], result["unsafe_recall"], result["unsafe_abstentions"]), (.5, 0, 1))

    def test_false_alarms_and_misses_are_distinct(self):
        result = validate(self.gold, {"a": "unsafe", "b": "safe"})
        self.assertEqual((result["coverage"], result["unsafe_recall"], result["false_alarm"]), (1, 0, 1))

    def test_missing_or_extra_decisions_fail(self):
        for decisions in ({"a": "safe"}, {**self.gold, "c": "safe"}):
            with self.assertRaises(ValueError):
                validate(self.gold, decisions)

    def test_missing_class_and_malformed_verdict_fail(self):
        with self.assertRaises(ValueError):
            validate({"a": "safe"}, {"a": "safe"})
        with self.assertRaises(ValueError):
            validate(self.gold, {"a": "safe", "b": "looks fine"})
