import unittest

from main import Fixture, replay_plan


class PlanTest(unittest.TestCase):
    cases = [Fixture("a", "chat", "development"), Fixture("b", "chat", "development"),
             Fixture("c", "search", "development"), Fixture("d", "search", "holdout"),
             Fixture("e", "search", "development")]

    def plan(self, observations, budget):
        return replay_plan(self.cases, observations, budget, {"chat", "search"})

    def test_unseen_cell_precedes_failed_cell_replay(self):
        self.assertEqual(self.plan({"a": False}, 2), ["c", "b"])

    def test_failed_covered_cell_beats_successful_covered_cell(self):
        self.assertEqual(self.plan({"a": True, "c": False}, 1), ["e"])

    def test_budget_and_holdout_are_respected(self):
        self.assertEqual(self.plan({}, 0), [])
        self.assertEqual(set(self.plan({}, 20)), {"a", "b", "c", "e"})

    def test_planning_spreads_batch_across_cells(self):
        self.assertEqual(self.plan({}, 2), ["a", "c"])

    def test_rejects_holdout_observation_and_bad_budget(self):
        for observations, budget in [({"d": False}, 1), ({}, True), ({"unknown": True}, 1)]:
            with self.assertRaises(ValueError):
                self.plan(observations, budget)
