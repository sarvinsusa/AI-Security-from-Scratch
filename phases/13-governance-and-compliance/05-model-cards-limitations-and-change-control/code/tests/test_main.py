from dataclasses import replace
import unittest

from main import Card, review


class CardTest(unittest.TestCase):
    baseline = Card("r1", "w1", "p1", "draft", ("English only",))

    def test_unchanged_evaluated_card_is_ready(self):
        self.assertEqual(review(self.baseline, self.baseline, {"r1"}), ((), "review ready"))

    def test_old_evidence_cannot_cover_new_policy(self):
        candidate = replace(self.baseline, release="r2", policy="p2")
        self.assertEqual(review(self.baseline, candidate, {"r1"}), (("policy",), "require candidate evaluation"))

    def test_changed_limitations_and_intended_use_are_visible(self):
        candidate = replace(self.baseline, release="r2", intended_use="summarize", limitations=("Synthetic only",))
        self.assertEqual(review(self.baseline, candidate, {"r2"}),
                         (("intended_use", "limitations"), "review ready"))

    def test_reusing_release_id_cannot_bypass_evaluation(self):
        candidate = replace(self.baseline, weights="w2")
        self.assertEqual(review(self.baseline, candidate, {"r1"}), (("weights",), "require a new release ID"))

    def test_missing_limitations_are_invalid(self):
        with self.assertRaises(ValueError):
            review(self.baseline, replace(self.baseline, limitations=()), {"r1"})
