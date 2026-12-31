import unittest

from main import Alert, page, quality


class QualityTest(unittest.TestCase):
    def test_duplicate_alerts_do_not_consume_extra_page_slots(self):
        alerts = [Alert("a", 9), Alert("a", 8), Alert("b", 7)]
        self.assertEqual(page(alerts, 2), {"a", "b"})

    def test_priority_then_case_id_determines_selection(self):
        alerts = [Alert("low", 1), Alert("z", 5), Alert("a", 5)]
        self.assertEqual(page(alerts, 1), {"a"})

    def test_paging_budget_can_lose_recall(self):
        truth = {"a": True, "b": False}
        alerts = [Alert("a", 1), Alert("b", 2)]
        self.assertEqual(quality({"a", "b"}, truth), (0.5, 1.0))
        self.assertEqual(quality(page(alerts, 1), truth), (0.0, 0.0))

    def test_undefined_is_not_perfect_quality(self):
        self.assertEqual(quality(set(), {"a": True}), (None, 0.0))
        self.assertEqual(quality({"a"}, {"a": False}), (0.0, None))

    def test_unlabeled_case_and_negative_budget_rejected(self):
        with self.assertRaises(ValueError):
            quality({"unknown"}, {"a": True})
        with self.assertRaises(ValueError):
            page([], -1)
