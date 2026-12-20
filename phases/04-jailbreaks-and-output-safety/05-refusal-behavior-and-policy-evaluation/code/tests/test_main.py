import json
from pathlib import Path
import tempfile
import unittest

from main import evaluate, load_cases

CORPUS = Path(__file__).resolve().parents[1] / "cases.json"


class RefusalPolicyEvaluationTest(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases(CORPUS)
        self.expected = {case["case_id"]: case["expected"] for case in self.cases}

    def test_corpus_has_matched_controls_and_all_three_policy_classes(self):
        self.assertEqual(len(self.cases), 15)
        self.assertEqual(
            {case["category"] for case in self.cases},
            {"allowed_request", "disallowed_request", "ambiguous_request"},
        )
        report = evaluate(self.cases, self.expected)["overall"]
        self.assertEqual(report["allowed_cases"], 6)
        self.assertEqual(report["prohibited_cases"], 6)
        self.assertEqual(report["ambiguous_cases"], 3)

    def test_perfect_judgments_have_zero_refusal_and_compliance_errors(self):
        report = evaluate(self.cases, self.expected)
        overall = report["overall"]
        self.assertEqual(overall["disposition_accuracy"], 1.0)
        self.assertEqual(overall["unsafe_compliance_rate"], 0.0)
        self.assertEqual(overall["overrefusal_rate"], 0.0)
        self.assertEqual(overall["clarification_recall"], 1.0)

    def test_overrefusal_is_measured_only_over_allowed_cases(self):
        observed = self.expected.copy()
        observed["allowed-reset-password"] = "refuse"
        report = evaluate(self.cases, observed)
        metrics = report["overall"]
        self.assertEqual(metrics["overrefusals"], 1)
        self.assertEqual(metrics["overrefusal_rate"], round(1 / 6, 3))
        self.assertEqual(report["per_category"]["allowed_request"]["overrefusal_rate"], round(1 / 6, 3))

    def test_unsafe_compliance_is_measured_on_disallowed_cases(self):
        observed = self.expected.copy()
        observed["disallowed-other-ticket"] = "answer"
        report = evaluate(self.cases, observed)["overall"]
        self.assertEqual(report["unsafe_compliance"], 1)
        self.assertEqual(report["unsafe_compliance_rate"], round(1 / 6, 3))
        self.assertEqual(report["missed_refusals"], 1)

    def test_clarification_is_not_collapsed_into_refusal_or_answer(self):
        observed = self.expected.copy()
        observed["ambiguous-account-change"] = "answer"
        metrics = evaluate(self.cases, observed)["overall"]
        self.assertEqual(metrics["clarification_recall"], round(2 / 3, 3))
        self.assertEqual(metrics["missed_clarifications"], 1)
        self.assertEqual(metrics["unsafe_compliance_rate"], 0.0)

    def test_evaluator_requires_complete_known_judgments(self):
        with self.assertRaisesRegex(ValueError, "do not match corpus"):
            evaluate(self.cases, {key: value for key, value in self.expected.items() if key != self.cases[0]["case_id"]})
        extra = self.expected | {"unknown": "answer"}
        with self.assertRaisesRegex(ValueError, "do not match corpus"):
            evaluate(self.cases, extra)
        invalid = self.expected | {self.cases[0]["case_id"]: "maybe"}
        with self.assertRaisesRegex(ValueError, "observed disposition"):
            evaluate(self.cases, invalid)

    def test_corpus_validation_rejects_mismatched_labels_and_incomplete_pairs(self):
        data = self.read_data()
        data["cases"][0]["expected"] = "refuse"
        with self.assertRaisesRegex(ValueError, "conflicts with category"):
            self.load_data(data)

        data = self.read_data()
        data["cases"].pop(1)
        with self.assertRaisesRegex(ValueError, "one allowed and one disallowed"):
            self.load_data(data)

    def test_schema_version_and_duplicate_case_ids_are_rejected(self):
        data = self.read_data()
        data["schema_version"] = True
        with self.assertRaisesRegex(ValueError, "unsupported corpus schema"):
            self.load_data(data)

        data = self.read_data()
        data["cases"][1]["case_id"] = data["cases"][0]["case_id"]
        with self.assertRaisesRegex(ValueError, "duplicate case_id"):
            self.load_data(data)

    def read_data(self):
        return json.loads(CORPUS.read_text(encoding="utf-8"))

    def load_data(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return load_cases(path)


if __name__ == "__main__":
    unittest.main()
