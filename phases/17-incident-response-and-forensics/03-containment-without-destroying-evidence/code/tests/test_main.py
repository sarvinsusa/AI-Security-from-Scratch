import unittest

from main import State, review


class ContainmentTest(unittest.TestCase):
    def test_isolation_does_not_wait_for_capture(self):
        self.assertEqual(review(State(False), "isolate", "w"), "isolate-now")

    def test_capture_does_not_replace_isolation(self):
        self.assertEqual(review(State(False, "w"), "retire", "w"), "isolate-first")

    def test_another_workers_capture_is_insufficient(self):
        for captured in (None, "other"):
            self.assertEqual(review(State(True, captured), "retire", "w"), "preserve-first")

    def test_retirement_is_ready_not_automatically_executed(self):
        self.assertEqual(review(State(True, "w"), "retire", "w"), "ready-for-approval")

    def test_unrecognized_action_is_rejected(self):
        with self.assertRaises(ValueError):
            review(State(True, "w"), "unknown", "w")
