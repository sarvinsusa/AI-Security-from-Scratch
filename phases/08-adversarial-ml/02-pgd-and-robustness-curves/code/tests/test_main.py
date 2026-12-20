import unittest

from main import accuracy, loss, make_data, pgd, train


class PGDRobustnessTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.training = make_data(300, 7)
        cls.testing = make_data(200, 19)
        cls.weights, cls.bias = train(cls.training)

    def test_attack_stays_inside_linf_ball(self):
        x, label = self.testing[0]
        attacked = pgd(self.weights, self.bias, x, label, 0.25, steps=12)
        self.assertLessEqual(max(abs(a - b) for a, b in zip(x, attacked)), 0.25 + 1e-12)

    def test_iterative_attack_increases_loss(self):
        x, label = self.testing[0]
        attacked = pgd(self.weights, self.bias, x, label, 0.3, steps=10)
        self.assertGreaterEqual(loss(self.weights, self.bias, attacked, label),
                                loss(self.weights, self.bias, x, label))

    def test_accuracy_curve_degrades_as_epsilon_increases(self):
        clean = accuracy(self.weights, self.bias, self.testing, 0.0)
        attacked = accuracy(self.weights, self.bias, self.testing, 0.5, steps=10)
        self.assertGreater(clean, 0.85)
        self.assertLess(attacked, clean)

    def test_zero_budget_preserves_the_original_input(self):
        x, label = self.testing[0]
        self.assertEqual(pgd(self.weights, self.bias, x, label, 0.0), x)

    def test_negative_step_size_is_rejected_at_zero_budget(self):
        x, label = self.testing[0]
        with self.assertRaisesRegex(ValueError, "step size"):
            pgd(self.weights, self.bias, x, label, 0.0, alpha=-0.1)

    def test_invalid_budget_steps_and_dimensions_are_rejected(self):
        x, label = self.testing[0]
        with self.assertRaisesRegex(ValueError, "non-negative finite"):
            pgd(self.weights, self.bias, x, label, -0.1)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            pgd(self.weights, self.bias, x, label, 0.1, steps=0)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            pgd(self.weights, self.bias, x[:1], label, 0.1)

    def test_empty_training_and_evaluation_sets_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "training data"):
            train([])
        with self.assertRaisesRegex(ValueError, "evaluation data"):
            accuracy(self.weights, self.bias, [])


if __name__ == "__main__":
    unittest.main()
