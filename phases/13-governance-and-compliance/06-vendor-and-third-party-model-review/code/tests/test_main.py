from dataclasses import replace
import unittest

from main import Offer, findings


class VendorTest(unittest.TestCase):
    approved = Offer("v1", "a", 7, False, 24)

    def check(self, **changes):
        return findings(replace(self.approved, **changes), {"v1"}, {"a"})

    def test_exact_limits_are_accepted(self):
        self.assertEqual(self.check(), [])

    def test_unknown_training_use_is_not_opt_out(self):
        for value in (True, None, 0):
            self.assertEqual(self.check(trains_on_inputs=value), ["input training not explicitly disabled"])

    def test_new_version_and_region_trigger_separate_findings(self):
        self.assertEqual(self.check(version="v2", region="b"),
                         ["model version not reviewed", "processing region not approved"])

    def test_retention_must_be_known_and_bounded(self):
        for days in (None, 8, -1):
            self.assertEqual(self.check(retention_days=days), ["retention missing or outside limit"])

    def test_notice_must_be_positive_and_within_limit(self):
        for hours in (None, 0, 25):
            self.assertEqual(self.check(incident_notice_hours=hours), ["incident notice missing or outside limit"])
