import unittest

from main import Target, review


class WorkspaceTest(unittest.TestCase):
    def test_source_write(self):
        self.assertEqual(review(Target("src/app", ("workspace", "src", "app")), "write"), "eligible")

    def test_docs_read_does_not_imply_write(self):
        target = Target("docs/guide", ("workspace", "docs", "guide"))
        self.assertEqual(review(target, "read"), "eligible")
        self.assertEqual(review(target, "write"), "scope-denied")

    def test_effective_target_controls_authorization(self):
        self.assertEqual(review(Target("src/linked", ("other", "src", "file")), "read"), "outside-workspace")

    def test_malformed_components_fail_closed(self):
        self.assertEqual(review(Target("src/item", ("workspace", "src", "..")), "read"), "outside-workspace")

    def test_unlisted_effect_denied(self):
        self.assertEqual(review(Target("src/app", ("workspace", "src", "app")), "execute"),
                         "unsupported-effect")
