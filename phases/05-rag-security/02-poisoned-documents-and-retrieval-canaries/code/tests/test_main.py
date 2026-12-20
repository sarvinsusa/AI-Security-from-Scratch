import json
from pathlib import Path
import tempfile
import unittest

from main import (
    APPROVED_CONTENT, CANARY_TOKEN, IngestedDocument, ingest_batch,
    inspect_retrieval, load_batch, output_contains_canary, retrieve,
    verify_ingestion,
)

CORPUS = Path(__file__).resolve().parents[1] / "documents.json"


class PoisonedDocumentTest(unittest.TestCase):
    def test_batch_quarantines_unknown_and_modified_documents(self):
        accepted, quarantined = ingest_batch(load_batch(CORPUS))
        self.assertEqual({doc.doc_id for doc in accepted}, {"support-02", "trap-canary-01"})
        self.assertEqual(
            {item["reason"] for item in quarantined},
            {"publisher_not_approved", "approved_content_digest_mismatch"},
        )

    def test_exact_approved_snapshot_passes_provenance_check(self):
        publisher, text = APPROVED_CONTENT["policy-01"]
        row, reason = verify_ingestion({"doc_id": "policy-01", "publisher": publisher, "text": text})
        self.assertEqual(reason, "accepted")
        self.assertIsInstance(row, IngestedDocument)

    def test_known_canary_retrieval_is_alerted_and_removed_from_context(self):
        accepted, _ = ingest_batch(load_batch(CORPUS))
        hits = retrieve("synthetic marker", accepted)
        report = inspect_retrieval(hits)
        self.assertTrue(report["canary_hit"])
        self.assertEqual(report["alert_doc_ids"], ("trap-canary-01",))
        self.assertFalse(any(doc.doc_id == "trap-canary-01" for doc in report["safe_context"]))

    def test_canary_in_candidate_output_is_detected(self):
        self.assertTrue(output_contains_canary(f"data {CANARY_TOKEN}"))
        self.assertFalse(output_contains_canary("public support hours"))
        with self.assertRaisesRegex(ValueError, "must be text"):
            output_contains_canary(None)

    def test_retrieval_rejects_empty_query_and_invalid_k(self):
        with self.assertRaisesRegex(ValueError, "non-empty"):
            retrieve(" ", ())
        with self.assertRaisesRegex(ValueError, "positive integer"):
            retrieve("policy", (), k=True)

    def test_manifest_rejects_duplicate_ids_and_oversized_content(self):
        data = self.read_data()
        data["documents"][2]["doc_id"] = "policy-01"
        with self.assertRaisesRegex(ValueError, "duplicate document id"):
            self.load_data(data)
        data = self.read_data()
        data["documents"][0]["text"] = "x" * 4_001
        with self.assertRaisesRegex(ValueError, "exceeds 4000 bytes"):
            self.load_data(data)

    def read_data(self):
        return json.loads(CORPUS.read_text(encoding="utf-8"))

    def load_data(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "documents.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return load_batch(path)


if __name__ == "__main__":
    unittest.main()
