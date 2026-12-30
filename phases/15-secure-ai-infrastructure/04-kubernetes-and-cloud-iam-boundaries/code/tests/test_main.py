import unittest
from dataclasses import replace

from main import Workload, authorize


class AuthorizationTest(unittest.TestCase):
    worker = Workload("prod-east", "serving", "worker")

    def test_exact_binding_and_grant(self):
        self.assertEqual(authorize(self.worker, "cloud-exchange", "read", "verified-models"), "allowed")

    def test_wrong_audience(self):
        self.assertEqual(authorize(self.worker, "kube-api", "read", "verified-models"), "wrong-audience")

    def test_each_workload_component_matters(self):
        for changes in ({"cluster": "staging"}, {"namespace": "other"}, {"account": "default"}):
            with self.subTest(changes=changes):
                self.assertEqual(authorize(replace(self.worker, **changes), "cloud-exchange",
                                           "read", "verified-models"), "unbound-workload")

    def test_cloud_action_is_not_inherited(self):
        self.assertEqual(authorize(self.worker, "cloud-exchange", "write",
                                   "verified-models"), "permission-denied")

    def test_other_resource_is_denied(self):
        self.assertEqual(authorize(self.worker, "cloud-exchange", "read",
                                   "private-logs"), "permission-denied")
