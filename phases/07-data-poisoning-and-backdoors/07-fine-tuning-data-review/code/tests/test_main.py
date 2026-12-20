import unittest

from main import SYNTHETIC_RECORDS, review_batch, review_record


class FineTuningReviewTest(unittest.TestCase):
    def setUp(self):
        self.good = dict(SYNTHETIC_RECORDS[0])

    def test_complete_reviewed_record_is_accepted(self):
        self.assertEqual(review_record(self.good), ("accept", "review_passed"))

    def test_unknown_source_is_quarantined_not_silently_trusted(self):
        candidate = {**self.good, "source": "new-upload"}
        self.assertEqual(review_record(candidate), ("quarantine", "source_not_reviewed"))

    def test_rights_and_consent_fail_closed(self):
        self.assertEqual(review_record({**self.good, "license": "restricted"}),
                         ("reject", "license_not_allowed"))
        self.assertEqual(review_record({**self.good, "consent": False}),
                         ("reject", "consent_not_granted"))

    def test_privacy_and_safety_pending_records_are_quarantined(self):
        self.assertEqual(review_record({**self.good, "pii_status": "unknown"}),
                         ("quarantine", "privacy_review_incomplete"))
        self.assertEqual(review_record({**self.good, "safety_review": "pending"}),
                         ("quarantine", "safety_review_incomplete"))

    def test_batch_counts_decisions_and_rejects_duplicate_ids(self):
        results, counts = review_batch(SYNTHETIC_RECORDS)
        self.assertEqual(counts, {"accept": 1, "quarantine": 3, "reject": 2})
        duplicate = [self.good, dict(self.good)]
        results, counts = review_batch(duplicate)
        self.assertEqual(counts, {"accept": 1, "reject": 1})
        self.assertEqual(results[1]["reason"], "duplicate_record_id")

    def test_malformed_and_oversized_records_are_rejected(self):
        self.assertEqual(review_record({}), ("reject", "invalid_record_shape"))
        oversized = {**self.good, "text": "x" * 2_001}
        self.assertEqual(review_record(oversized), ("reject", "text_too_large"))
        with self.assertRaisesRegex(ValueError, "non-empty sequence"):
            review_batch([])

    def test_split_and_consent_schema_are_validated(self):
        self.assertEqual(review_record({**self.good, "split": "future"}), ("reject", "invalid_split"))
        self.assertEqual(review_record({**self.good, "consent": 1}), ("reject", "invalid_consent_field"))


if __name__ == "__main__":
    unittest.main()
