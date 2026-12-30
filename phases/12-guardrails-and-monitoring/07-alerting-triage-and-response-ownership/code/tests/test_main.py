import unittest

from main import Router


class RouterTest(unittest.TestCase):
    def setUp(self):
        self.router = Router({"api": "platform"}, "security", 5)
        self.key = ("api", "spike")

    def test_repeats_do_not_extend_deadline(self):
        self.router.record(*self.key, 10)
        repeat = self.router.record(*self.key, 14)
        self.assertEqual((repeat.count, repeat.deadline), (2, 15))
        self.assertEqual(self.router.overdue(15), [(self.key, "security")])

    def test_before_deadline_and_acknowledged_do_not_escalate(self):
        self.router.record(*self.key, 10)
        self.assertEqual(self.router.overdue(14), [])
        self.router.acknowledge(self.key, "platform")
        self.assertEqual(self.router.overdue(15), [])

    def test_unrelated_actor_cannot_acknowledge(self):
        self.router.record(*self.key, 10)
        with self.assertRaises(PermissionError):
            self.router.acknowledge(self.key, "unknown")
        self.assertEqual(self.router.overdue(15), [(self.key, "security")])

    def test_same_rule_for_different_services_does_not_merge(self):
        self.router.record(*self.key, 10)
        other = self.router.record("unknown-api", "spike", 10)
        self.assertEqual((other.owner, other.count), ("security", 1))
        self.assertEqual(len(self.router.overdue(15)), 2)

    def test_clock_rollback_is_rejected(self):
        self.router.record(*self.key, 10)
        with self.assertRaises(ValueError):
            self.router.overdue(9)
