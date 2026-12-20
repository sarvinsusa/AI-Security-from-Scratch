import unittest

from main import (
    Sample, cap_contributions, clean_label_poison, clean_samples, predict,
)


class CleanLabelPoisonTest(unittest.TestCase):
    def test_clean_model_classifies_target_as_class_zero(self):
        self.assertEqual(predict(clean_samples(), (0.1, 0.1)), 0)

    def test_poison_samples_keep_verified_labels(self):
        poison = clean_label_poison()
        self.assertTrue(all(sample.label == 1 and sample.label_verified for sample in poison))

    def test_nearby_correctly_labeled_cluster_changes_target_prediction(self):
        samples = clean_samples() + clean_label_poison()
        self.assertEqual(predict(samples, (0.1, 0.1)), 1)

    def test_contributor_cap_blocks_cluster_without_rejecting_clean_controls(self):
        samples = clean_samples() + clean_label_poison()
        capped = cap_contributions(samples, per_contributor=1)
        self.assertEqual(predict(capped, (0.1, 0.1)), 0)
        self.assertIn("source-a", {sample.contributor for sample in capped})
        self.assertNotEqual(len(capped), len(samples))

    def test_other_clean_class_remains_available(self):
        self.assertEqual(predict(clean_samples(), (4.1, 4.1)), 1)

    def test_invalid_labels_dimensions_and_caps_are_rejected(self):
        invalid = Sample("bad", "source", (0.1, 0.1), 1, False)
        with self.assertRaisesRegex(ValueError, "trusted source review"):
            predict([invalid], (0.1, 0.1), k=1)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            predict(clean_samples(), (0.1,))
        with self.assertRaisesRegex(ValueError, "positive integer"):
            cap_contributions(clean_samples(), 0)


if __name__ == "__main__":
    unittest.main()
