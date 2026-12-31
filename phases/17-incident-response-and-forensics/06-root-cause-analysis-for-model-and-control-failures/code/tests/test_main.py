import unittest

from main import Replay, assess


def matrix(model=False, control=False, incident=True, reference=False):
    return [Replay("baseline", "healthy", reference), Replay("candidate", "healthy", model),
            Replay("baseline", "degraded", control), Replay("candidate", "degraded", incident)]


class CauseTest(unittest.TestCase):
    def test_interaction_requires_joint_condition(self):
        self.assertEqual(assess(matrix()), "joint-condition")

    def test_single_changes_are_distinguished(self):
        self.assertEqual(assess(matrix(model=True)), "model-change-reproduces")
        self.assertEqual(assess(matrix(control=True)), "control-change-reproduces")

    def test_both_single_changes_can_reproduce(self):
        self.assertEqual(assess(matrix(model=True, control=True)), "both-individually-reproduce")

    def test_inconclusive_and_bad_reference_are_distinct(self):
        self.assertEqual(assess(matrix(incident=False)), "not-reproduced")
        self.assertEqual(assess(matrix(reference=True)), "reference-also-fails")

    def test_duplicate_or_missing_cell_is_invalid(self):
        rows = matrix()
        for invalid in (rows[:-1], rows + rows[:1]):
            with self.assertRaises(ValueError):
                assess(invalid)
