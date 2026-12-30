import unittest

from main import export_counts


class ExportTest(unittest.TestCase):
    def test_threshold_is_inclusive_and_singletons_are_hidden(self):
        result = export_counts([("a", "allowed"), ("b", "allowed"), ("c", "blocked")], minimum=2)
        self.assertEqual(result, {"allowed": 2})

    def test_neither_ids_nor_grand_totals_are_exported(self):
        self.assertEqual(export_counts([("user-1", "error"), ("user-2", "error")], minimum=2), {"error": 2})

    def test_duplicate_participant_cannot_raise_group_size(self):
        with self.assertRaisesRegex(ValueError, "distinct"):
            export_counts([("a", "allowed"), ("a", "allowed")], minimum=2)

    def test_empty_or_small_batch_releases_no_counts(self):
        for batch in ([], [("a", "blocked")]):
            self.assertEqual(export_counts(batch, minimum=2), {})

    def test_free_text_and_invalid_minimum_are_rejected(self):
        with self.assertRaises(ValueError):
            export_counts([("a", "private message")], minimum=2)
        with self.assertRaises(ValueError):
            export_counts([], minimum=1)
