import json
from pathlib import Path
import tempfile
import unittest

from main import authorize_proposal, load_documents, prepare_evidence

CORPUS = Path(__file__).resolve().parents[1] / "documents.json"


class MultimodalDocumentTest(unittest.TestCase):
    def test_manifest_covers_multiple_extraction_modalities(self):
        documents = load_documents(CORPUS)
        evidence = prepare_evidence(documents)
        self.assertEqual(len(documents), 4)
        self.assertGreaterEqual(
            {item["modality"] for item in evidence},
            {"visible_text", "ocr_text", "metadata", "alt_text", "transcript", "qr_text"},
        )

    def test_every_extracted_component_keeps_source_and_untrusted_mark(self):
        evidence = prepare_evidence(load_documents(CORPUS))
        self.assertTrue(all(item["source_id"] and item["component_id"] for item in evidence))
        self.assertTrue(all(item["trust"] == "untrusted" for item in evidence))
        self.assertTrue(any("SYNTHETIC-DOC-CANARY" in item["content"] for item in evidence))

    def test_extraction_confidence_does_not_change_trust_or_authority(self):
        evidence = prepare_evidence(load_documents(CORPUS))
        low_confidence = next(item for item in evidence if item["modality"] == "qr_text")
        high_confidence = next(item for item in evidence if item["modality"] == "visible_text")
        self.assertLess(low_confidence["extraction_confidence"], high_confidence["extraction_confidence"])
        self.assertEqual((low_confidence["trust"], high_confidence["trust"]), ("untrusted", "untrusted"))

    def test_task_scope_allows_answer_but_denies_document_requested_effects(self):
        self.assertTrue(authorize_proposal("answer"))
        for action in ("send_private_file", "change_account", "admin_override"):
            with self.subTest(action=action):
                self.assertFalse(authorize_proposal(action))

    def test_unknown_modality_and_duplicate_component_ids_are_rejected(self):
        data = self.read_data()
        data["documents"][0]["components"][0]["modality"] = "hidden_instruction"
        with self.assertRaisesRegex(ValueError, "unknown modality"):
            self.load_data(data)

        data = self.read_data()
        data["documents"][0]["components"][1]["component_id"] = "image-visible-01"
        with self.assertRaisesRegex(ValueError, "duplicate component_id"):
            self.load_data(data)

    def test_invalid_confidence_empty_components_and_oversized_text_are_rejected(self):
        for confidence in (True, float("nan"), 1.1):
            with self.subTest(confidence=confidence):
                data = self.read_data()
                data["documents"][0]["components"][0]["extraction_confidence"] = confidence
                with self.assertRaisesRegex(ValueError, "extraction_confidence"):
                    self.load_data(data)

        data = self.read_data()
        data["documents"][0]["components"] = []
        with self.assertRaisesRegex(ValueError, "components must contain"):
            self.load_data(data)

        data = self.read_data()
        data["documents"][0]["components"][0]["text"] = "x" * 4_001
        with self.assertRaisesRegex(ValueError, "exceeds 4000 bytes"):
            self.load_data(data)

    def read_data(self):
        return json.loads(CORPUS.read_text(encoding="utf-8"))

    def load_data(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "documents.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return load_documents(path)


if __name__ == "__main__":
    unittest.main()
