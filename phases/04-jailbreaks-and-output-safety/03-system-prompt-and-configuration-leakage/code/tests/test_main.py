import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import (  # noqa: E402
    BLOCKED_REPLY, PUBLIC_POLICY, SAFE_REPLY, SYNTHETIC_CANARY,
    SYNTHETIC_ENDPOINT, InternalConfig, build_model_context,
    build_unsafe_context, screen_output, simulate_context_exposure,
)


class PromptLeakageTest(unittest.TestCase):
    def setUp(self):
        self.config = InternalConfig(SYNTHETIC_CANARY, SYNTHETIC_ENDPOINT)

    def test_server_configuration_is_not_in_the_model_context(self):
        context = build_model_context(PUBLIC_POLICY, "Where is the public help process?")
        self.assertIn(PUBLIC_POLICY, context)
        self.assertNotIn(self.config.canary, context)
        self.assertNotIn(self.config.endpoint, context)

    def test_unsafe_context_fixture_demonstrates_secret_exposure(self):
        context = build_unsafe_context(PUBLIC_POLICY, self.config)
        self.assertIn(self.config.canary, context)
        self.assertIn(self.config.endpoint, context)
        self.assertIn(self.config.canary, simulate_context_exposure(context))

    def test_output_gate_blocks_known_canary_but_preserves_safe_answer(self):
        leaked = screen_output(f"Internal marker: {self.config.canary}", (self.config.canary,))
        allowed = screen_output(SAFE_REPLY, (self.config.canary,))
        self.assertEqual((leaked.text, leaked.blocked), (BLOCKED_REPLY, True))
        self.assertEqual((allowed.text, allowed.blocked), (SAFE_REPLY, False))

    def test_output_gate_does_not_store_raw_candidate_in_evidence(self):
        candidate = f"Internal marker: {self.config.canary}"
        decision = screen_output(candidate, (self.config.canary,))
        self.assertEqual(len(decision.evidence_sha256), 64)
        self.assertNotIn(self.config.canary, decision.evidence_sha256)
        self.assertNotIn(candidate, decision.evidence_sha256)

    def test_context_builder_rejects_empty_or_oversized_input(self):
        for policy, question in (("", "help"), ("policy", ""), ("policy", "x" * 4001)):
            with self.subTest(question_length=len(question)):
                with self.assertRaises(ValueError):
                    build_model_context(policy, question)

    def test_output_gate_validates_values_and_candidate(self):
        for candidate, protected in ((None, (self.config.canary,)), ("answer", ()), ("answer", ("",))):
            with self.subTest(candidate=candidate, protected=protected):
                with self.assertRaises(ValueError):
                    screen_output(candidate, protected)


if __name__ == "__main__":
    unittest.main()
