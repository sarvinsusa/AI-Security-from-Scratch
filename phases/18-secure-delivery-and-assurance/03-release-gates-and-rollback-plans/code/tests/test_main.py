import unittest

from main import Release, decide


class ReleaseTest(unittest.TestCase):
    new, old = Release("new", 3), Release("old", 3)

    def test_exact_minimum_evidence(self):
        self.assertEqual(decide(self.new, self.new, self.old, set(), 9, 0), "observe")
        self.assertEqual(decide(self.new, self.new, self.old, set(), 10, 0), "eligible-to-promote")

    def test_candidate_must_match_eligible_tested_bundle(self):
        self.assertEqual(decide(self.new, self.old, self.old, set(), 10, 0), "hold-candidate")
        self.assertEqual(decide(self.new, self.new, self.old, {"new"}, 10, 0), "hold-candidate")

    def test_one_boundary_failure_overrides_sample_minimum(self):
        self.assertEqual(decide(self.new, self.new, self.old, set(), 1, 1), "request-rollback")
        self.assertEqual(decide(self.new, self.new, self.old, {"new"}, 1, 1), "request-rollback")

    def test_revoked_fallback_requires_containment_on_failure(self):
        self.assertEqual(decide(self.new, self.new, self.old, {"old"}, 1, 1), "contain-and-escalate")

    def test_incompatible_or_identical_fallback_blocks_promotion(self):
        for fallback in (Release("old", 2), self.new):
            self.assertEqual(decide(self.new, self.new, fallback, set(), 10, 0), "hold-rollback-plan")
