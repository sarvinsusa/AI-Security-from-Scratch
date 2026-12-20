import copy
import unittest

from main import APPROVED_ROWS, TRUSTED_MANIFEST, validate_rows, verify_release


class TrainingIntegrityGateTest(unittest.TestCase):
    def test_trusted_release_passes_integrity_and_structure_gates(self):
        self.assertEqual(verify_release(copy.deepcopy(APPROVED_ROWS), TRUSTED_MANIFEST),
                         (True, "release_accepted"))

    def test_content_change_and_row_reordering_fail_trusted_digest(self):
        changed = copy.deepcopy(APPROVED_ROWS)
        changed[0]["text"] += " changed"
        self.assertEqual(verify_release(changed, TRUSTED_MANIFEST),
                         (False, "dataset_digest_mismatch"))
        reordered = list(reversed(APPROVED_ROWS))
        self.assertEqual(verify_release(reordered, TRUSTED_MANIFEST),
                         (False, "dataset_digest_mismatch"))

    def test_untrusted_or_malformed_manifest_fails_closed(self):
        manifest = {**TRUSTED_MANIFEST, "release_id": "attacker-release"}
        self.assertEqual(verify_release(APPROVED_ROWS, manifest), (False, "manifest_not_trusted"))
        self.assertEqual(verify_release(APPROVED_ROWS, {}), (False, "invalid_manifest_shape"))
        wrong_type = {**TRUSTED_MANIFEST, "schema_version": True}
        self.assertEqual(verify_release(APPROVED_ROWS, wrong_type), (False, "invalid_manifest_types"))

    def test_row_count_mismatch_is_rejected(self):
        self.assertEqual(verify_release(APPROVED_ROWS[:-1], TRUSTED_MANIFEST),
                         (False, "row_count_mismatch"))

    def test_split_group_and_exact_content_leaks_are_detected(self):
        rows = copy.deepcopy(APPROVED_ROWS)
        rows[2]["group_id"] = rows[0]["group_id"]
        self.assertEqual(validate_rows(rows), (False, "group_leaks_across_splits"))
        rows = copy.deepcopy(APPROVED_ROWS)
        rows[2]["text"] = rows[0]["text"]
        self.assertEqual(validate_rows(rows), (False, "exact_content_leaks_across_splits"))

    def test_duplicate_ids_invalid_labels_and_bad_shapes_are_rejected(self):
        rows = copy.deepcopy(APPROVED_ROWS)
        rows[1]["sample_id"] = rows[0]["sample_id"]
        self.assertEqual(validate_rows(rows), (False, "duplicate_sample_id"))
        rows = copy.deepcopy(APPROVED_ROWS)
        rows[0]["label"] = True
        self.assertEqual(validate_rows(rows), (False, "invalid_label"))
        self.assertEqual(validate_rows([{"extra": "field"}]), (False, "invalid_row_shape"))


if __name__ == "__main__":
    unittest.main()
