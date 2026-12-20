import unittest

from main import BASELINE, CASES, MINIMUMS, REGRESSED, SUITE_VERSION, gate, run_suite


class RobustnessCiGateTest(unittest.TestCase):
    def test_baseline_passes_all_versioned_families(self):
        report = run_suite(*BASELINE)
        self.assertEqual(report["suite_version"], SUITE_VERSION)
        self.assertEqual(gate(report), [])

    def test_regression_fails_the_linf_robustness_threshold(self):
        failures = gate(run_suite(*REGRESSED))
        self.assertTrue(any(message.startswith("linf: perturbed accuracy") for message in failures))

    def test_metrics_are_reported_separately_for_each_family(self):
        report = run_suite(*BASELINE)
        self.assertEqual(set(report["families"]), set(MINIMUMS))
        for metrics in report["families"].values():
            self.assertEqual(metrics["count"], 2)
            self.assertEqual(metrics["clean_accuracy"], 1.0)
            self.assertEqual(metrics["perturbed_accuracy"], 1.0)

    def test_benign_controls_do_not_count_as_attack_failures(self):
        controls = [case for case in CASES if case.family == "benign_control"]
        report = run_suite(*BASELINE, cases=controls)
        self.assertEqual(report["families"]["benign_control"]["perturbed_accuracy"], 1.0)

    def test_missing_family_fails_closed(self):
        controls = [case for case in CASES if case.family == "benign_control"]
        failures = gate(run_suite(*BASELINE, cases=controls))
        self.assertTrue(any("linf: missing" in message for message in failures))

    def test_malformed_case_is_rejected(self):
        from main import Case

        with self.assertRaisesRegex(ValueError, "dimensions"):
            run_suite(*BASELINE, cases=(Case("bad", (1.0,), (), 1),))


if __name__ == "__main__":
    unittest.main()
