import unittest

from main import audit


MARKER = "LABCANARY_7maJ2s0pW84nTX3z"
CONTROL = "LABCANARY_K4c095jZXB83tGq6"


class CanaryTest(unittest.TestCase):
    def test_counts_repeated_outputs_and_unique_canaries_separately(self):
        self.assertEqual(audit([MARKER, f"{MARKER} {MARKER}"], {MARKER}, {CONTROL}), {
            "transcripts": 2, "flagged": 2, "planted_seen": 1, "held_out_seen": 0,
        })

    def test_benign_and_partial_markers_do_not_match(self):
        report = audit(["benign text", MARKER[:-1], MARKER + "suffix"], {MARKER}, {CONTROL})
        self.assertEqual(report["flagged"], 0)

    def test_punctuation_bounds_exact_match(self):
        self.assertEqual(audit([f"({MARKER})"], {MARKER}, {CONTROL})["flagged"], 1)

    def test_control_is_reported_separately(self):
        report = audit([CONTROL], {MARKER}, {CONTROL})
        self.assertEqual((report["flagged"], report["held_out_seen"]), (0, 1))

    def test_overlapping_cohorts_or_empty_evidence_fail(self):
        with self.assertRaises(ValueError):
            audit([MARKER], {MARKER}, {MARKER})
        with self.assertRaises(ValueError):
            audit([], {MARKER}, {CONTROL})
