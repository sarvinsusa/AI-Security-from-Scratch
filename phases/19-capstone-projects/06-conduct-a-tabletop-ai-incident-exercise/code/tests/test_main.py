import unittest

from main import Observation, score


class TabletopTest(unittest.TestCase):
    def test_exact_deadline_counts(self):
        self.assertEqual(score("r", [Observation("r", "triage", 5, True)])["triage"], "timely")

    def test_late_is_not_missing(self):
        self.assertEqual(score("r", [Observation("r", "isolate", 11, True)])["isolate"], "late")

    def test_unverified_capture_does_not_count(self):
        self.assertEqual(score("r", [Observation("r", "preserve", 3, False)])["preserve"], "missing")

    def test_other_runs_do_not_supply_evidence(self):
        self.assertEqual(score("r", [Observation("other", "isolate", 3, True)])["isolate"], "missing")

    def test_earliest_verified_in_window_wins(self):
        observations = [Observation("r", "triage", 8, True), Observation("r", "triage", 3, True)]
        self.assertEqual(score("r", observations)["triage"], "timely")
