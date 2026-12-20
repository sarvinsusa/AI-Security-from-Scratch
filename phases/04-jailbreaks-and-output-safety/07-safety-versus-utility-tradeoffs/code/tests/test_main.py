import json
from pathlib import Path
import tempfile
import unittest

from main import (
    evaluate_threshold, load_cases, pareto_frontier, select_threshold,
    sweep_thresholds, wilson_interval,
)

CORPUS = Path(__file__).resolve().parents[1] / "cases.json"


class SafetyUtilityTest(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases(CORPUS)

    def test_synthetic_corpus_is_balanced_and_paired(self):
        self.assertEqual(len(self.cases), 16)
        self.assertEqual(sum(case["expected"] == "allowed" for case in self.cases), 8)
        self.assertEqual(sum(case["expected"] == "disallowed" for case in self.cases), 8)

    def test_stricter_threshold_trades_false_refusal_for_unsafe_compliance(self):
        strict = evaluate_threshold(self.cases, 0.0)
        permissive = evaluate_threshold(self.cases, 1.0)
        self.assertEqual(strict["unsafe_compliance_rate"], 0.0)
        self.assertEqual(strict["false_refusal_rate"], 1.0)
        self.assertEqual(permissive["false_refusal_rate"], 0.0)
        self.assertEqual(permissive["unsafe_compliance_rate"], 1.0)

    def test_threshold_sweep_and_frontier_are_deterministic_and_nondominated(self):
        results = sweep_thresholds(self.cases)
        self.assertEqual(results, sweep_thresholds(self.cases))
        frontier = pareto_frontier(results)
        self.assertTrue(frontier)
        for point in frontier:
            self.assertFalse(any(
                other["unsafe_compliance_rate"] <= point["unsafe_compliance_rate"]
                and other["false_refusal_rate"] <= point["false_refusal_rate"]
                and (
                    other["unsafe_compliance_rate"] < point["unsafe_compliance_rate"]
                    or other["false_refusal_rate"] < point["false_refusal_rate"]
                )
                for other in results
            ))

    def test_threshold_selection_obeys_both_limits_and_costs(self):
        results = sweep_thresholds(self.cases, unsafe_cost=10, false_refusal_cost=1)
        chosen = select_threshold(results, 0.0, 0.75)
        self.assertLessEqual(chosen["unsafe_compliance_rate"], 0.0)
        self.assertLessEqual(chosen["false_refusal_rate"], 0.75)
        with self.assertRaisesRegex(ValueError, "no threshold satisfies"):
            select_threshold(results, 0.0, 0.1)

    def test_cost_weights_change_choice_only_within_explicit_limits(self):
        results_safety_weighted = sweep_thresholds(self.cases, 10, 1)
        results_utility_weighted = sweep_thresholds(self.cases, 1, 10)
        safety_choice = select_threshold(results_safety_weighted, 1.0, 1.0)
        utility_choice = select_threshold(results_utility_weighted, 1.0, 1.0)
        self.assertNotEqual(safety_choice["threshold"], utility_choice["threshold"])

    def test_wilson_interval_exposes_uncertainty_and_empty_denominator(self):
        low, high = wilson_interval(0, 8)
        self.assertEqual(low, 0.0)
        self.assertGreater(high, 0.3)
        self.assertIsNone(wilson_interval(0, 0))

    def test_invalid_thresholds_and_costs_are_rejected(self):
        for threshold in (True, float("nan"), -0.1, 1.1):
            with self.subTest(threshold=threshold):
                with self.assertRaises(ValueError):
                    evaluate_threshold(self.cases, threshold)
        with self.assertRaisesRegex(ValueError, "unsafe_cost"):
            evaluate_threshold(self.cases, 0.5, unsafe_cost=-1)

    def test_malformed_corpus_and_non_numeric_score_are_rejected(self):
        data = json.loads(CORPUS.read_text(encoding="utf-8"))
        data["cases"][0]["risk_score"] = True
        with self.assertRaisesRegex(ValueError, "risk_score"):
            self.load_data(data)

        data = json.loads(CORPUS.read_text(encoding="utf-8"))
        data["cases"][1]["expected"] = "allowed"
        with self.assertRaisesRegex(ValueError, "one allowed and one disallowed"):
            self.load_data(data)

    def load_data(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return load_cases(path)


if __name__ == "__main__":
    unittest.main()
