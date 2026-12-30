import unittest
from dataclasses import replace

from main import Ticket, review


class TicketTest(unittest.TestCase):
    ticket = Ticket("prod/worker", "store", 100, 160)

    def check(self, ticket=None, now=100, audience="store", active=True):
        workloads = frozenset({"prod/worker"}) if active else frozenset()
        return review(ticket or self.ticket, now=now, audience=audience, active_workloads=workloads)

    def test_valid_window(self):
        self.assertEqual(self.check(), "allowed")
        self.assertEqual(self.check(now=159), "allowed")

    def test_outside_window(self):
        for tick in (99, 160):
            self.assertEqual(self.check(now=tick), "outside-validity")

    def test_short_lifetime_is_enforced(self):
        for expiry in (100, 161):
            self.assertEqual(self.check(replace(self.ticket, expires_at=expiry)), "invalid-lifetime")

    def test_deactivation_overrides_unexpired_ticket(self):
        self.assertEqual(self.check(active=False), "inactive-workload")

    def test_other_audience_denied(self):
        self.assertEqual(self.check(audience="other"), "wrong-audience")
