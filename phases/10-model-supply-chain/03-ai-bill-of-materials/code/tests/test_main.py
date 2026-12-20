import unittest

from main import build_bom


def item(identifier, dependencies=()):
    return {"id": identifier, "name": identifier, "version": "1", "kind": "model",
            "license": "LicenseRef-Internal", "supplier": "fixture",
            "bytes": identifier.encode(), "dependencies": list(dependencies)}


class BomTest(unittest.TestCase):
    def test_records_model_and_data_digests_and_dependencies(self):
        result = build_bom([item("vocab"), item("model", ["vocab"])])
        self.assertEqual(result["format"], "AI-BOM-1")
        self.assertEqual(result["components"][1]["dependencies"], ["vocab"])
        self.assertEqual(len(result["components"][1]["sha256"]), 64)

    def test_duplicate_component_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            build_bom([item("model"), item("model")])

    def test_unknown_self_and_duplicate_edges_rejected(self):
        for component in (item("a", ["missing"]), item("a", ["a"]), item("a", ["b", "b"])):
            with self.subTest(component=component), self.assertRaises(ValueError):
                build_bom([component, item("b")])

    def test_mutated_bytes_change_digest(self):
        first, second = build_bom([item("model")]), build_bom([{**item("model"), "bytes": b"other"}])
        self.assertNotEqual(first["components"][0]["sha256"], second["components"][0]["sha256"])

    def test_malformed_component_rejected(self):
        with self.assertRaisesRegex(ValueError, "schema"):
            build_bom([{"id": "partial"}])
