import unittest

from main import Evidence, PROFILE, gaps


class ProfileTest(unittest.TestCase):
    def setUp(self):
        self.records = {function: Evidence(kind, "r1", True) for function, kind in PROFILE.items()}

    def test_approved_release_passes(self):
        self.assertEqual(gaps("r1", self.records), [])

    def test_missing_owner_evidence_is_visible(self):
        del self.records["GOVERN"]
        self.assertEqual(gaps("r1", self.records), [("GOVERN", "missing")])

    def test_prior_release_evaluation_does_not_transfer(self):
        self.records["MEASURE"] = Evidence("evaluation", "r0", True)
        self.assertEqual(gaps("r1", self.records), [("MEASURE", "wrong kind or release")])

    def test_context_is_not_rollback_evidence(self):
        self.records["MANAGE"] = self.records["MAP"]
        self.assertEqual(gaps("r1", self.records), [("MANAGE", "wrong kind or release")])

    def test_pending_is_not_approved(self):
        self.records["MAP"] = Evidence("context-and-harms", "r1", False)
        self.assertEqual(gaps("r1", self.records), [("MAP", "not approved")])
