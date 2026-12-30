import unittest

from main import Pool, admit


class PlacementTest(unittest.TestCase):
    def test_exact_fit_for_dedicated_tenant(self):
        self.assertEqual(admit(Pool("a", 2), "a", True, 2, 4, 2), "eligible")

    def test_dedicated_pool_never_accepts_other_tenants(self):
        self.assertEqual(admit(Pool("b", 8), "a", False, 0, 8, 1), "wrong-tenant")

    def test_sensitive_request_needs_dedicated_pool(self):
        self.assertEqual(admit(Pool(None, 8), "a", True, 0, 8, 1), "dedicated-required")

    def test_capacity_and_quota_are_independent(self):
        self.assertEqual(admit(Pool(None, 1), "a", False, 0, 8, 2), "pool-capacity")
        self.assertEqual(admit(Pool(None, 8), "a", False, 7, 8, 2), "tenant-quota")

    def test_invalid_work_cannot_credit_a_quota(self):
        self.assertEqual(admit(Pool(None, 8), "a", False, 0, 8, -1), "invalid-allocation")
