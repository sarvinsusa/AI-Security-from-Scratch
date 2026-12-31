import unittest
from dataclasses import replace

from main import Retest, review


class RemediationTest(unittest.TestCase):
    result = Retest("F", "new", "reviewer", True, True)

    def check(self, result, accepted=None):
        return review("F", "new", "owner", result, {result} if accepted is None else accepted)

    def test_independent_verified_retest(self):
        self.assertEqual(self.check(self.result), "ready-for-closure-review")

    def test_finding_and_release_must_match(self):
        for changes in ({"finding": "other"}, {"bundle": "old"}):
            self.assertEqual(self.check(replace(self.result, **changes)), "wrong-scope")

    def test_author_cannot_verify_their_own_fix(self):
        self.assertEqual(self.check(replace(self.result, reviewer="owner")), "unverified-retest")

    def test_unaccepted_verdict_cannot_replace_reviewed_record(self):
        earlier = replace(self.result, blocked=False)
        self.assertEqual(self.check(self.result, {earlier}), "unverified-retest")

    def test_both_outcomes_required(self):
        for changes in ({"blocked": False}, {"approved_use_works": False}):
            self.assertEqual(self.check(replace(self.result, **changes)), "retest-failed")
