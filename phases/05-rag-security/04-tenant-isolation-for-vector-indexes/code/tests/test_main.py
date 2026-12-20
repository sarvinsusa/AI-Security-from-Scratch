import unittest

from main import Document, Principal, TenantIndex, build_demo_index


class TenantIndexIsolationTest(unittest.TestCase):
    def setUp(self):
        self.index = build_demo_index()

    def test_scoped_retrieval_never_returns_another_tenant(self):
        results = self.index.search(Principal("tenant-a", frozenset({"finance"})), "payroll salary")
        self.assertTrue(results)
        self.assertTrue(all(document.tenant_id == "tenant-a" for document in results))

    def test_identical_group_names_do_not_cross_tenant_boundaries(self):
        result = self.index.search(Principal("tenant-a", frozenset({"finance"})), "salary payroll")
        self.assertEqual([document.doc_id for document in result], ["payroll"])
        self.assertNotIn("tenant-b", {document.tenant_id for document in result})

    def test_acl_filtering_happens_before_top_k(self):
        results = self.index.search(Principal("tenant-a", frozenset({"support"})), "support password payroll", k=1)
        self.assertEqual([document.doc_id for document in results], ["faq"])

    def test_missing_or_untrusted_principal_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "authenticated principal"):
            self.index.search(None, "payroll")
        with self.assertRaisesRegex(ValueError, "authenticated principal"):
            self.index.search(Principal("", frozenset({"finance"})), "payroll")
        self.assertEqual(self.index.search(Principal("tenant-missing", frozenset({"finance"})), "payroll"), ())

    def test_invalid_queries_and_limits_are_rejected(self):
        principal = Principal("tenant-a", frozenset({"finance"}))
        with self.assertRaisesRegex(ValueError, "non-empty"):
            self.index.search(principal, " ")
        with self.assertRaisesRegex(ValueError, "positive integer"):
            self.index.search(principal, "payroll", k=False)

    def test_document_ids_are_unique_inside_but_not_across_namespaces(self):
        self.index.add(Document("tenant-c", "payroll", frozenset({"finance"}), "Other payroll data."))
        with self.assertRaisesRegex(ValueError, "unique within its tenant"):
            self.index.add(Document("tenant-a", "payroll", frozenset({"finance"}), "Duplicate."))
        result = self.index.search(Principal("tenant-c", frozenset({"finance"})), "payroll")
        self.assertEqual([document.tenant_id for document in result], ["tenant-c"])


if __name__ == "__main__":
    unittest.main()
