import copy
import unittest

from main import STAGES, digest, seal_stage, verify_chain


class PipelineTest(unittest.TestCase):
    def setUp(self):
        self.source = digest(b"dataset")
        self.configs = {stage: digest(stage.encode()) for stage in STAGES}
        self.receipts, current, previous = [], self.source, ""
        for stage in STAGES:
            output = digest((stage + "-output").encode())
            receipt = seal_stage(stage, current, output, self.configs[stage], previous)
            self.receipts.append(receipt)
            current, previous = output, receipt["receipt"]

    def test_full_chain_returns_published_model_digest(self):
        self.assertEqual(verify_chain(self.receipts, self.source, self.configs), self.receipts[-1]["output"])

    def test_receipt_mutation_or_reordering_fails(self):
        changed = copy.deepcopy(self.receipts)
        changed[1]["output"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "chain|receipt"):
            verify_chain(changed, self.source, self.configs)
        with self.assertRaisesRegex(ValueError, "order"):
            verify_chain(list(reversed(self.receipts)), self.source, self.configs)

    def test_unapproved_recipe_fails(self):
        with self.assertRaisesRegex(ValueError, "configuration"):
            verify_chain(self.receipts, self.source, {**self.configs, "train": "0" * 64})

    def test_source_data_change_fails_at_first_stage(self):
        with self.assertRaisesRegex(ValueError, "chain"):
            verify_chain(self.receipts, "0" * 64, self.configs)

    def test_missing_stage_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "every stage"):
            verify_chain(self.receipts[:-1], self.source, self.configs)
