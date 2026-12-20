import unittest

from main import (
    CLEAN_TRAIN, HELD_OUT, TARGET_LABEL, TRIGGER, guarded_predict, poisoned_training,
    predict, train, trigger_success_rate,
)


class TriggerBackdoorTest(unittest.TestCase):
    def setUp(self):
        self.clean = train(CLEAN_TRAIN)
        self.poisoned = train(poisoned_training(CLEAN_TRAIN))

    def test_clean_model_classifies_held_out_examples(self):
        self.assertTrue(all(predict(self.clean, text) == label for text, label in HELD_OUT))

    def test_triggered_poison_moves_trigger_to_attacker_target(self):
        self.assertNotEqual(predict(self.clean, TRIGGER), TARGET_LABEL)
        self.assertEqual(predict(self.poisoned, TRIGGER), TARGET_LABEL)

    def test_clean_accuracy_can_remain_while_trigger_success_rises(self):
        clean_accuracy = sum(predict(self.poisoned, text) == label for text, label in HELD_OUT) / len(HELD_OUT)
        asr = trigger_success_rate(self.poisoned, [(TRIGGER, 0)] * 10)
        self.assertEqual(clean_accuracy, 1.0)
        self.assertEqual(asr, 1.0)

    def test_known_trigger_is_blocked_but_benign_request_is_allowed(self):
        self.assertEqual(guarded_predict(self.poisoned, f"request {TRIGGER}"), (False, None))
        allowed, label = guarded_predict(self.poisoned, "allow access")
        self.assertTrue(allowed)
        self.assertEqual(label, 1)

    def test_bad_training_labels_and_empty_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "labels"):
            train([("allow access", True)])
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            train([])
        with self.assertRaisesRegex(ValueError, "non-empty"):
            predict(self.clean, " ")

    def test_poison_count_and_trigger_evaluation_must_be_valid(self):
        with self.assertRaisesRegex(ValueError, "non-negative integer"):
            poisoned_training(CLEAN_TRAIN, -1)
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            trigger_success_rate(self.poisoned, [])


if __name__ == "__main__":
    unittest.main()
