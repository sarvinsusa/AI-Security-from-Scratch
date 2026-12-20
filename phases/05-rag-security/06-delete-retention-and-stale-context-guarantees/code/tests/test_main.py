import unittest

from main import Document, RagLifecycle, build_demo


class RagDeletionLifecycleTest(unittest.TestCase):
    def setUp(self):
        self.store = build_demo()

    def test_tombstone_blocks_retrieval_before_async_physical_purge(self):
        self.assertEqual(self.store.retrieve("tenant-a", "account recovery"), ("doc-1",))
        result = self.store.request_delete("tenant-a", "doc-1")
        self.assertEqual(result, {"tombstoned": True, "purge_pending": True})
        self.assertEqual(self.store.retrieve("tenant-a", "account recovery"), ())
        self.assertEqual(self.store.state()["chunks"], 2)

    def test_deletion_invalidates_caches_and_cached_reads_fail_closed(self):
        self.assertEqual(self.store.read_cache("tenant-a", "recovery-query"), ("doc-1",))
        self.store.request_delete("tenant-a", "doc-1")
        self.assertEqual(self.store.read_cache("tenant-a", "recovery-query"), ())
        self.assertEqual(self.store.state()["cache_entries"], 0)

    def test_purge_removes_source_and_all_derived_records_idempotently(self):
        self.store.request_delete("tenant-a", "doc-1")
        state = self.store.complete_purge("tenant-a", "doc-1")
        self.assertEqual((state["sources"], state["chunks"], state["vectors"]), (1, 1, 1))
        self.assertEqual(state["purge_pending"], 0)
        repeated = self.store.complete_purge("tenant-a", "doc-1")
        self.assertEqual(repeated["sources"], 1)

    def test_late_indexing_cannot_resurrect_tombstoned_document(self):
        delayed = Document("tenant-a", "doc-1", "v1", "Synthetic account recovery steps.")
        self.store.request_delete("tenant-a", "doc-1")
        self.assertFalse(self.store.index_derivatives(delayed))
        self.assertEqual(self.store.retrieve("tenant-a", "account recovery"), ())

    def test_same_document_id_in_another_tenant_is_not_deleted(self):
        self.store.request_delete("tenant-a", "doc-1")
        self.assertEqual(self.store.retrieve("tenant-b", "payroll recovery"), ("doc-1",))

    def test_unknown_delete_tombstones_id_to_prevent_orphan_resurrection(self):
        self.store.request_delete("tenant-a", "orphan")
        self.assertFalse(self.store.index_derivatives(Document("tenant-a", "orphan", "v1", "Late stale text.")))
        self.assertEqual(self.store.retrieve("tenant-a", "late stale"), ())
        with self.assertRaisesRegex(ValueError, "explicit reauthorization"):
            self.store.publish(Document("tenant-a", "orphan", "v2", "New content."))

    def test_invalid_queries_and_delete_scope_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.store.retrieve("", "query")
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.store.retrieve("tenant-a", " ")
        with self.assertRaisesRegex(ValueError, "requires an existing tombstone"):
            self.store.complete_purge("tenant-a", "missing")

    def test_bad_cache_and_document_fields_fail_explicitly(self):
        with self.assertRaisesRegex(ValueError, "cache_key"):
            self.store.cache_results("tenant-a", None, [])
        with self.assertRaisesRegex(ValueError, "doc_id"):
            self.store.cache_results("tenant-a", "cache", [None])
        with self.assertRaisesRegex(ValueError, "version"):
            self.store.publish(Document("tenant-a", "new", "", "Synthetic text."))

    def test_repeated_delete_request_keeps_one_tombstone_event(self):
        self.store.request_delete("tenant-a", "doc-1")
        self.store.request_delete("tenant-a", "doc-1")
        self.assertEqual(self.store.state()["tombstones"], 1)
        self.assertEqual(self.store.state()["audit_records"], 1)


if __name__ == "__main__":
    unittest.main()
