import unittest

from main import Observation, classify


class TaxonomyTest(unittest.TestCase):
    def test_verified_prevention_can_be_monitored(self):
        self.assertEqual(classify(Observation("retrieval", "blocked", True)), ("prevented", "monitor"))

    def test_context_is_not_confirmed_external_disclosure(self):
        self.assertEqual(classify(Observation("retrieval", "context-admitted", True)),
                         ("internal-exposure", "contain-and-scope"))

    def test_unverified_effect_is_suspected(self):
        for outcome in ("blocked", "disclosed", "unknown"):
            self.assertEqual(classify(Observation("retrieval", outcome, False)),
                             ("suspected", "investigate"))

    def test_verified_effects_are_escalated(self):
        for boundary, outcome in (("retrieval", "disclosed"), ("tool", "committed")):
            self.assertEqual(classify(Observation(boundary, outcome, True)),
                             ("confirmed-impact", "escalate"))

    def test_wrong_stage_outcome_is_not_a_valid_observation(self):
        with self.assertRaises(ValueError):
            classify(Observation("tool", "context-admitted", True))
