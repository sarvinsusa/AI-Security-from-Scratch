import unittest

from main import Trace, TraceStore


class TraceStoreTest(unittest.TestCase):
    def setUp(self):
        self.store = TraceStore(5)
        self.store.record("a", "alice", {"action": "answer", "prompt": "secret", "tools": ["secret"]}, 10)

    def test_only_allowlisted_fields_are_available(self):
        self.assertEqual(self.store.read("a", 14), Trace("alice", "answer", 15))
        self.assertNotIn("secret", repr(self.store.read("a", 14)))

    def test_expiry_denies_reads_even_before_purge(self):
        with self.assertRaises(KeyError):
            self.store.read("a", 15)
        self.assertEqual(self.store.purge_expired(15), 1)
        self.assertEqual(self.store.purge_expired(15), 0)

    def test_subject_deletion_preserves_other_subject(self):
        self.store.record("b", "bob", {"action": "refuse"}, 11)
        self.assertEqual(self.store.delete_subject("alice"), 1)
        with self.assertRaises(KeyError):
            self.store.read("a", 12)
        self.assertEqual(self.store.read("b", 12).subject, "bob")

    def test_duplicate_does_not_extend_lifetime(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.store.record("a", "alice", {"action": "answer"}, 12)
        self.assertEqual(self.store.read("a", 12).expires_at, 15)

    def test_clock_rollback_cannot_resurrect_expired_data(self):
        with self.assertRaises(KeyError):
            self.store.read("a", 15)
        with self.assertRaisesRegex(ValueError, "monotonic"):
            self.store.read("a", 14)
