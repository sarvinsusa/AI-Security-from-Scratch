import unittest

from main import Boundary, review


class BoundaryTest(unittest.TestCase):
    baseline = frozenset({"authenticated-caller", "bounded-input"})

    def test_covered_ingress(self):
        self.assertEqual(review(Boundary("client", "api", controls=self.baseline)), ())

    def test_unclassified_edge_still_requires_baseline(self):
        self.assertEqual(review(Boundary("a", "b")), ("authenticated-caller", "bounded-input"))

    def test_tenant_edge_requires_object_check(self):
        edge = Boundary("api", "store", crosses_tenant_scope=True, controls=self.baseline)
        self.assertEqual(review(edge), ("resource-authorization",))

    def test_effect_edge_requires_authorization_and_audit(self):
        edge = Boundary("agent", "tool", has_external_effect=True, controls=self.baseline)
        self.assertEqual(review(edge), ("effect-audit", "effect-authorization"))

    def test_combined_edge_needs_both_sets_of_controls(self):
        controls = self.baseline | {"resource-authorization", "effect-authorization"}
        self.assertEqual(review(Boundary("agent", "tool", True, True, controls)), ("effect-audit",))
