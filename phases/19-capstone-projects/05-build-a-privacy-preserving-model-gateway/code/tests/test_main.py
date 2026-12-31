import unittest

from main import prepare


class GatewayTest(unittest.TestCase):
    record = {"category": "billing", "summary": "invoice question", "account_id": "synthetic-7"}

    def test_explicit_projection(self):
        self.assertEqual(prepare("classify", "approved-provider", self.record),
                         {"category": "billing", "summary": "invoice question"})

    def test_minimal_purpose_does_not_get_summary(self):
        self.assertEqual(prepare("count", "local-model", self.record), {"category": "billing"})

    def test_an_approved_provider_is_not_approved_for_every_purpose(self):
        with self.assertRaises(PermissionError):
            prepare("count", "approved-provider", self.record)

    def test_category_required(self):
        with self.assertRaises(ValueError):
            prepare("count", "local-model", {"summary": "question"})

    def test_invalid_selected_values_fail_instead_of_truncating(self):
        for value in (" ", "x" * 81):
            with self.assertRaises(ValueError):
                prepare("classify", "approved-provider", self.record | {"summary": value})
