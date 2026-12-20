import unittest

from main import IngestionGate, make_record

KEY = b"source-key"


class ProvenanceTrustTest(unittest.TestCase):
    def setUp(self):
        self.gate = IngestionGate({"source-a": KEY}, max_records_per_contributor=2)

    def record(self, sample_id="s-1", nonce="n-1", text="Synthetic sample.", label=1):
        return make_record(KEY, sample_id, "source-a", label, text, nonce)

    def test_valid_signed_record_is_accepted(self):
        self.assertEqual(self.gate.ingest(self.record()), (True, "accepted"))

    def test_payload_tampering_invalidates_signature(self):
        changed = {**self.record(), "text": "Changed after signature."}
        self.assertEqual(self.gate.ingest(changed), (False, "signature_mismatch"))

    def test_unknown_contributor_is_rejected_even_with_a_valid_signature(self):
        outsider = make_record(KEY, "s-x", "not-registered", 1, "Synthetic.", "n-x")
        self.assertEqual(self.gate.ingest(outsider), (False, "unknown_contributor"))

    def test_replayed_nonce_and_duplicate_sample_id_are_rejected(self):
        original = self.record()
        self.assertTrue(self.gate.ingest(original)[0])
        replay = self.record(sample_id="s-2")
        duplicate_id = self.record(nonce="n-2")
        self.assertEqual(self.gate.ingest(replay), (False, "replayed_nonce"))
        self.assertEqual(self.gate.ingest(duplicate_id), (False, "duplicate_sample_id"))

    def test_contributor_quota_limits_signed_bursts(self):
        gate = IngestionGate({"source-a": KEY}, max_records_per_contributor=1)
        self.assertTrue(gate.ingest(self.record())[0])
        second = self.record(sample_id="s-2", nonce="n-2")
        self.assertEqual(gate.ingest(second), (False, "contributor_quota_exceeded"))

    def test_schema_label_and_size_are_checked(self):
        self.assertEqual(self.gate.ingest({}), (False, "invalid_record_shape"))
        bad_label = self.record(label=True)
        self.assertEqual(self.gate.ingest(bad_label), (False, "invalid_label"))
        too_large = self.record(text="x" * 2_001)
        self.assertEqual(self.gate.ingest(too_large), (False, "text_too_large"))

    def test_invalid_quota_is_rejected_at_configuration(self):
        with self.assertRaisesRegex(ValueError, "positive integer"):
            IngestionGate({"source-a": KEY}, 0)


if __name__ == "__main__":
    unittest.main()
