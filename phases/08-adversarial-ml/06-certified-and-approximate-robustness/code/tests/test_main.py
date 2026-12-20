import itertools
import unittest

from main import certify_linf, predict, sampled_robust_rate


class RobustnessCertificateTest(unittest.TestCase):
    def setUp(self):
        self.weights = (1.0, -0.5)
        self.bias = 0.1

    def test_wide_margin_is_certified_for_every_box_corner(self):
        point, eps = (1.5, 0.0), 0.2
        label = predict(self.weights, self.bias, point)
        self.assertTrue(certify_linf(self.weights, self.bias, point, label, eps)["certified"])
        for delta in itertools.product((-eps, eps), repeat=2):
            moved = tuple(value + shift for value, shift in zip(point, delta))
            self.assertEqual(predict(self.weights, self.bias, moved), label)

    def test_near_boundary_point_is_not_certified(self):
        point, eps = (0.1, 0.0), 0.2
        label = predict(self.weights, self.bias, point)
        self.assertFalse(certify_linf(self.weights, self.bias, point, label, eps)["certified"])

    def test_empirical_rate_is_a_fraction_not_a_certificate(self):
        rate = sampled_robust_rate(self.weights, self.bias, (0.1, 0.0), 1, 0.2, samples=100, seed=7)
        self.assertGreaterEqual(rate, 0.0)
        self.assertLessEqual(rate, 1.0)
        self.assertFalse(certify_linf(self.weights, self.bias, (0.1, 0.0), 1, 0.2)["certified"])

    def test_wrong_clean_label_cannot_receive_a_certificate(self):
        result = certify_linf(self.weights, self.bias, (1.5, 0), 0, 0.1)
        self.assertFalse(result["certified"])

    def test_invalid_budget_samples_and_label_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "non-negative"):
            certify_linf(self.weights, self.bias, (1, 0), 1, -0.1)
        with self.assertRaisesRegex(ValueError, "positive integer"):
            sampled_robust_rate(self.weights, self.bias, (1, 0), 1, 0.1, samples=0)
        with self.assertRaisesRegex(ValueError, "label must"):
            certify_linf(self.weights, self.bias, (1, 0), True, 0.1)

    def test_dimension_and_finite_values_are_checked(self):
        with self.assertRaisesRegex(ValueError, "dimension"):
            predict(self.weights, self.bias, (1.0,))
        with self.assertRaisesRegex(ValueError, "finite"):
            predict((float("nan"),), 0, (1.0,))


if __name__ == "__main__":
    unittest.main()
