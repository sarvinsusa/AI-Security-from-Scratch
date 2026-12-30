import unittest
from dataclasses import replace

from main import Event, Pending, accept


class CallbackTest(unittest.TestCase):
    def setUp(self):
        self.pending = {"job": Pending("webhook", "worker", 30)}
        self.seen = set()
        self.event = Event("webhook", "worker", "evt", "job")

    def test_expected_event_consumes_correlation(self):
        self.assertEqual(accept(self.event, self.pending, self.seen, 29), "accepted")
        self.assertNotIn("job", self.pending)

    def test_wrong_context_does_not_consume_operation(self):
        wrong = replace(self.event, channel="mcp")
        self.assertEqual(accept(wrong, self.pending, self.seen, 29), "wrong-context")
        self.assertEqual(accept(self.event, self.pending, self.seen, 29), "accepted")

    def test_expired_operation_does_not_record_success(self):
        self.assertEqual(accept(self.event, self.pending, self.seen, 30), "expired")
        self.assertFalse(self.seen)

    def test_duplicate_event_has_distinct_status(self):
        accept(self.event, self.pending, self.seen, 29)
        self.assertEqual(accept(self.event, self.pending, self.seen, 29), "duplicate")

    def test_new_event_id_cannot_repeat_a_completed_operation(self):
        accept(self.event, self.pending, self.seen, 29)
        fresh = replace(self.event, event_id="new")
        self.assertEqual(accept(fresh, self.pending, self.seen, 29), "no-pending-operation")
