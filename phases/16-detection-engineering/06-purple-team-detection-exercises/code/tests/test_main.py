import unittest
from dataclasses import replace

from main import Exercise, Observation, assess


class ExerciseTest(unittest.TestCase):
    exercise = Exercise("run", "case", 10, 15, "R")
    alert = Observation("run", "case", 15, "R")

    def test_exact_deadline_passes(self):
        self.assertEqual(assess(self.exercise, [self.alert]), "observed")

    def test_wrong_run_case_and_rule_do_not_count(self):
        self.assertEqual(assess(self.exercise, [
            replace(self.alert, run="old"), replace(self.alert, case="other"),
            replace(self.alert, rule="other"),
        ]), "missing")

    def test_late_is_distinct_from_missing(self):
        self.assertEqual(assess(self.exercise, [replace(self.alert, tick=16)]), "late")

    def test_prestart_observation_is_not_evidence(self):
        self.assertEqual(assess(self.exercise, [replace(self.alert, tick=9)]), "missing")

    def test_control_checks_any_alert_in_window(self):
        control = replace(self.exercise, rule=None)
        self.assertEqual(assess(control, []), "quiet-control")
        self.assertEqual(assess(control, [self.alert]), "unexpected-alert")
