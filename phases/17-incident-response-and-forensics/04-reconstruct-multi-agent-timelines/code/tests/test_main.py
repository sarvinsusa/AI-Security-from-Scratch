import unittest
from graphlib import CycleError

from main import Event, layers


class TimelineTest(unittest.TestCase):
    def test_parent_precedes_child_despite_clock_skew(self):
        events = [Event("child", "b", 1, ("parent",)), Event("parent", "a", 9)]
        self.assertEqual(layers(events), [("parent",), ("child",)])

    def test_parallel_branches_join_after_both_parents(self):
        events = [Event("b", "a", 5), Event("a", "b", 2), Event("join", "c", 3, ("a", "b"))]
        self.assertEqual(layers(events), [("a", "b"), ("join",)])

    def test_missing_parent_is_not_invented(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            layers([Event("a", "a", 1, ("missing",))])

    def test_duplicate_id_is_ambiguous(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            layers([Event("a", "a", 1), Event("a", "b", 2)])

    def test_cycle_cannot_be_an_executable_timeline(self):
        with self.assertRaises(CycleError):
            layers([Event("a", "a", 1, ("b",)), Event("b", "b", 2, ("a",))])
