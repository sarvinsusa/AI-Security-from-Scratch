import unittest

from main import Dependency, Plugin, normalize, review


DIGEST = "a" * 64
SOURCE = "https://packages.example.test"
POLICY = {"reporter": {"source": "https://plugins.example.test/reporter",
                       "capabilities": frozenset({"read-report"})}}


class ProvenanceTest(unittest.TestCase):
    def setUp(self):
        self.dep = Dependency("Safe_Runtime", "1.2.3", SOURCE, DIGEST, ())
        self.plugin = Plugin("reporter", POLICY["reporter"]["source"], DIGEST, frozenset({"read-report"}))

    def validate(self, dep=None, plugin=None):
        return review([dep or self.dep], [plugin or self.plugin], {"safe-runtime"}, {SOURCE}, POLICY)

    def test_normalized_name_and_approved_plugin_pass(self):
        self.assertEqual(normalize("Safe_Runtime"), "safe-runtime")
        self.assertEqual(self.validate(), [])

    def test_unapproved_or_lookalike_dependency_fails(self):
        bad = Dependency("safe-runtimex", "1.2.3", SOURCE, DIGEST, ())
        self.assertTrue(any("not approved" in error for error in self.validate(dep=bad)))

    def test_floating_version_source_and_digest_fail(self):
        bad = Dependency("safe-runtime", "latest", "https://other.invalid", "0", ())
        errors = self.validate(dep=bad)
        self.assertEqual(len(errors), 3)

    def test_unlocked_transitive_dependency_fails(self):
        bad = Dependency("safe-runtime", "1.2.3", SOURCE, DIGEST, ("missing-lib",))
        self.assertTrue(any("unresolved dependency" in error for error in self.validate(dep=bad)))

    def test_plugin_capability_expansion_and_source_change_fail(self):
        expanded = Plugin("reporter", self.plugin.source, DIGEST, frozenset({"read-report", "network"}))
        self.assertTrue(any("capabilities" in error for error in self.validate(plugin=expanded)))
        other = Plugin("reporter", "https://plugins.example.test/other", DIGEST, frozenset({"read-report"}))
        self.assertTrue(any("source" in error for error in self.validate(plugin=other)))
