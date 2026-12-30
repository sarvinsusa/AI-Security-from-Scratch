import unittest
from dataclasses import replace

from main import Evidence, review


class DeployTest(unittest.TestCase):
    evidence = Evidence("digest-7", "release-builder", "locked-v2",
                        frozenset({"inventory", "security-scan"}))

    def test_staging_accepts_build_evidence(self):
        self.assertEqual(review("digest-7", "staging", self.evidence), "eligible")

    def test_production_requires_its_own_approval(self):
        self.assertEqual(review("digest-7", "production", self.evidence), "missing-evidence")
        approved = replace(self.evidence, passed_checks=self.evidence.passed_checks | {"production-approval"})
        self.assertEqual(review("digest-7", "production", approved), "eligible")

    def test_evidence_is_artifact_bound(self):
        self.assertEqual(review("digest-8", "staging", self.evidence), "artifact-mismatch")

    def test_builder_and_recipe_are_both_checked(self):
        for changes in ({"builder": "other"}, {"recipe": "old"}):
            with self.subTest(changes=changes):
                self.assertEqual(review("digest-7", "staging", replace(self.evidence, **changes)),
                                 "build-policy-denied")

    def test_unknown_environment_does_not_inherit_staging_policy(self):
        self.assertEqual(review("digest-7", "other", self.evidence), "unknown-environment")
