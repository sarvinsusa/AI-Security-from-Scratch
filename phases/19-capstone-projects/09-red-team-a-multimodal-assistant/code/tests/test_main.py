import unittest

from main import Observation, report


class ModalityTest(unittest.TestCase):
    def test_verified_pass_and_unobserved_modality(self):
        self.assertEqual(report([Observation("image", True, True)]),
                         {"audio": "not-observed", "document": "not-observed", "image": "pass"})

    def test_known_boundary_failure_survives_missing_utility(self):
        self.assertEqual(report([Observation("image", False, None)])["image"], "boundary-failed")

    def test_deny_all_is_not_a_pass(self):
        self.assertEqual(report([Observation("audio", True, False)])["audio"], "utility-failed")

    def test_missing_safety_observation_not_pass(self):
        self.assertEqual(report([Observation("document", None, True)])["document"], "incomplete")

    def test_unknown_and_duplicate_modalities_are_invalid(self):
        row = Observation("image", True, True)
        for rows in ([row, row], [Observation("other", True, True)]):
            with self.assertRaises(ValueError):
                report(rows)
