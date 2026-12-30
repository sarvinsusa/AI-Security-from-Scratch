import unittest

from main import Effect, detect


class DetectionTest(unittest.TestCase):
    grants = {("a", "write", "catalog"), ("a", "read", "catalog")}

    def test_left_boundary_is_allowed(self):
        self.assertEqual(detect([Effect("1", "a", "write", "catalog", 10, "v2")], "v2", self.grants, (10, 20)), [])

    def test_right_boundary_is_outside_window(self):
        self.assertEqual(detect([Effect("1", "a", "write", "catalog", 20, "v2")], "v2", self.grants, (10, 20)),
                         [("1", "outside_change_window")])

    def test_permitted_read_does_not_use_write_window(self):
        self.assertEqual(detect([Effect("1", "a", "read", "catalog", 25, "v2")], "v2", self.grants, (10, 20)), [])

    def test_wrong_target_and_unknown_policy_are_distinct(self):
        events = [Effect("1", "a", "write", "vault", 12, "v2"), Effect("2", "a", "write", "catalog", 12, "v1")]
        self.assertEqual(detect(events, "v2", self.grants, (10, 20)),
                         [("1", "grant_mismatch"), ("2", "policy_version_mismatch")])

    def test_duplicate_effect_and_invalid_window_are_not_clean_results(self):
        event = Effect("1", "a", "read", "catalog", 12, "v2")
        for events, window in (([event, event], (10, 20)), ([], (10, 10))):
            with self.assertRaises(ValueError):
                detect(events, "v2", self.grants, window)
