import unittest
from dataclasses import replace

from main import Action, Claim, review


class UpdateTest(unittest.TestCase):
    claim = Claim("Service isolated.", "e1")
    action = Action("restrict", "owner", 5, "check")

    def check(self, claim=None, action=None, unknowns=(), now=4):
        return review((claim or self.claim,), unknowns, (action or self.action,),
                      {self.claim}, {("restrict", "check")}, now)

    def test_verified_facts_and_completion_are_ready_for_review(self):
        self.assertEqual(self.check(), "ready-for-closure-review")

    def test_same_reference_does_not_support_different_claim(self):
        self.assertEqual(self.check(claim=replace(self.claim, statement="No impact.")), "unverified-claim")

    def test_unknowns_keep_follow_up_open_even_if_actions_verified(self):
        self.assertEqual(self.check(unknowns=("Impact still being assessed.",)), "follow-up-open")

    def test_exact_deadline_and_action_bound_verification(self):
        action = replace(self.action, action_id="other")
        self.assertEqual(self.check(action=action, now=4), "follow-up-open")
        self.assertEqual(self.check(action=action, now=5), "overdue-action")

    def test_missing_owner_does_not_count_as_a_plan(self):
        self.assertEqual(self.check(action=replace(self.action, owner=" ")), "invalid-actions")
