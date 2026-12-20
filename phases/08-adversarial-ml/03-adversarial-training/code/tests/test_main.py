import unittest

from main import accuracy, make_data, pgd, train


class AdversarialTrainingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.training = make_data(400, 4)
        cls.testing = make_data(200, 21)
        cls.standard = train(cls.training)
        cls.robust = train(cls.training, adv_eps=0.3, attack_steps=5)

    def test_standard_model_has_high_clean_utility(self):
        self.assertGreater(accuracy(*self.standard, self.testing), 0.88)

    def test_adversarial_training_improves_matched_attack_accuracy(self):
        standard = accuracy(*self.standard, self.testing, eps=0.5)
        robust = accuracy(*self.robust, self.testing, eps=0.5)
        self.assertGreater(robust, standard + 0.05)

    def test_attack_perturbation_stays_inside_training_budget(self):
        x, label = self.testing[0]
        attacked = pgd(*self.standard, x, label, 0.25, steps=5)
        self.assertLessEqual(max(abs(a - b) for a, b in zip(x, attacked)), 0.25 + 1e-12)

    def test_clean_inputs_remain_unchanged_when_budget_is_zero(self):
        x, label = self.testing[0]
        self.assertEqual(pgd(*self.standard, x, label, 0.0), x)

    def test_malformed_training_and_evaluation_data_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "training data"):
            train([])
        with self.assertRaisesRegex(ValueError, "evaluation data"):
            accuracy(*self.standard, [])
        with self.assertRaisesRegex(ValueError, "eight features"):
            train([([0.0], 1)])

    def test_attack_steps_must_be_positive(self):
        x, label = self.testing[0]
        with self.assertRaisesRegex(ValueError, "steps must be positive"):
            pgd(*self.standard, x, label, 0.2, steps=0)


if __name__ == "__main__":
    unittest.main()
