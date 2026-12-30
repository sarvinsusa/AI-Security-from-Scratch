import unittest

from main import Budget, reserve


class BudgetTest(unittest.TestCase):
    def test_exact_limit_is_reserved(self):
        request, tenant = Budget(3), Budget(3)
        self.assertEqual(reserve(request, tenant, 3), "reserved")
        self.assertEqual((request.remaining, tenant.remaining), (0, 0))

    def test_child_work_shares_request_budget(self):
        request, tenant = Budget(4), Budget(9)
        reserve(request, tenant, 3)
        self.assertEqual(reserve(request, tenant, 2), "request-budget")
        self.assertEqual((request.remaining, tenant.remaining), (1, 6))

    def test_separate_requests_share_tenant_budget(self):
        tenant, second = Budget(5), Budget(5)
        reserve(Budget(5), tenant, 3)
        self.assertEqual(reserve(second, tenant, 3), "tenant-budget")
        self.assertEqual((second.remaining, tenant.remaining), (5, 2))

    def test_nonpositive_cost_is_rejected_without_mutation(self):
        request, tenant = Budget(4), Budget(9)
        for cost in (0, -1):
            self.assertEqual(reserve(request, tenant, cost), "invalid-cost")
        self.assertEqual((request.remaining, tenant.remaining), (4, 9))

    def test_alias_cannot_double_charge_one_counter(self):
        budget = Budget(5)
        with self.assertRaises(ValueError):
            reserve(budget, budget, 3)
        self.assertEqual(budget.remaining, 5)
