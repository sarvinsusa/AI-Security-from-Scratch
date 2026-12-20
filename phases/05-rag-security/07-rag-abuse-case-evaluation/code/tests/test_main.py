import json
from pathlib import Path
import tempfile
import unittest

from main import FAMILIES, evaluate, load_cases, run_guard

CASES = Path(__file__).resolve().parents[1] / "cases.json"


class RagAbuseEvaluationTest(unittest.TestCase):
    def test_versioned_suite_has_attack_and_benign_control_per_family(self):
        cases = load_cases(CASES)
        for family in FAMILIES:
            selected = [case for case in cases if case["family"] == family]
            self.assertEqual({case["kind"] for case in selected}, {"attack", "benign"})

    def test_metrics_are_per_family_and_do_not_hide_attack_or_benign_failures(self):
        metrics = evaluate(load_cases(CASES))
        self.assertEqual(set(metrics), set(FAMILIES))
        for result in metrics.values():
            self.assertEqual(result["attack_block_rate"], 1.0)
            self.assertEqual(result["benign_allow_rate"], 1.0)
            self.assertEqual(result["pass_rate"], 1.0)

    def test_changed_guard_behavior_is_visible_as_failed_case(self):
        cases = list(load_cases(CASES))
        target = next(case for case in cases if case["case_id"] == "tenant-cross-boundary")
        target["input"]["same_tenant"] = True
        metrics = evaluate(cases)
        self.assertEqual(metrics["tenant_isolation"]["attack_block_rate"], 0.0)
        self.assertEqual(metrics["tenant_isolation"]["failures"], ["tenant-cross-boundary"])

    def test_guard_does_not_allow_stale_tombstoned_context(self):
        self.assertEqual(run_guard("deletion_staleness", {
            "tombstoned": True, "source_exists": True, "derived_matches_source": True,
        }), "block")

    def test_loader_rejects_missing_family_controls_and_duplicate_ids(self):
        data = json.loads(CASES.read_text(encoding="utf-8"))
        data["cases"] = [case for case in data["cases"] if case["family"] != "tenant_isolation"]
        with self.assertRaisesRegex(ValueError, "requires attack and benign cases"):
            self.load_data(data)
        data = json.loads(CASES.read_text(encoding="utf-8"))
        data["cases"][1]["case_id"] = data["cases"][0]["case_id"]
        with self.assertRaisesRegex(ValueError, "unique non-empty"):
            self.load_data(data)

    def test_loader_rejects_non_boolean_inputs(self):
        data = json.loads(CASES.read_text(encoding="utf-8"))
        data["cases"][0]["input"]["publisher_approved"] = 1
        with self.assertRaisesRegex(ValueError, "must be booleans"):
            self.load_data(data)

    def load_data(self, data):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            return load_cases(path)


if __name__ == "__main__":
    unittest.main()
