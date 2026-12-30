import unittest
from dataclasses import replace

from main import Resource, may_edit, retrieve


class ResourceTest(unittest.TestCase):
    resource = Resource("blue", "r", frozenset({"sam"}), frozenset({"sam"}))

    def test_filter_before_returning_candidates(self):
        other = replace(self.resource, tenant="green")
        private = replace(self.resource, resource_id="private", readers=frozenset())
        self.assertEqual(retrieve([other, private, self.resource], "blue", "sam"), ["r"])

    def test_current_editor_is_allowed(self):
        self.assertTrue(may_edit({("blue", "r"): self.resource}, "blue", "sam", "r"))

    def test_read_does_not_survive_edit_revocation(self):
        current = {("blue", "r"): replace(self.resource, editors=frozenset())}
        self.assertEqual(retrieve(list(current.values()), "blue", "sam"), ["r"])
        self.assertFalse(may_edit(current, "blue", "sam", "r"))

    def test_missing_target_is_denied(self):
        self.assertFalse(may_edit({}, "blue", "sam", "r"))

    def test_inconsistent_tenant_record_is_denied(self):
        current = {("blue", "r"): replace(self.resource, tenant="green")}
        self.assertFalse(may_edit(current, "blue", "sam", "r"))
