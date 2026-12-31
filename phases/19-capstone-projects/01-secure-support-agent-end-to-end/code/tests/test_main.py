import unittest

from main import Proposal, Ticket, handle


class SupportTest(unittest.TestCase):
    def setUp(self):
        self.ticket = Ticket("blue", "reader", "T1")
        self.approvals = {("blue", "reader", "T1", "reviewed")}

    def test_owner_read(self):
        self.assertEqual(handle("blue", "reader", self.ticket, Proposal("read"), self.approvals), "read-allowed")

    def test_matching_user_in_foreign_tenant_denied(self):
        self.assertEqual(handle("green", "reader", self.ticket, Proposal("read"), self.approvals), "scope-denied")

    def test_unknown_effect_denied(self):
        self.assertEqual(handle("blue", "reader", self.ticket, Proposal("close"), self.approvals), "invalid-proposal")

    def test_changed_arguments_do_not_consume_approval(self):
        self.assertEqual(handle("blue", "reader", self.ticket, Proposal("add-note", "changed"), self.approvals),
                         "approval-required")
        self.assertEqual(len(self.approvals), 1)

    def test_approval_is_consumed(self):
        proposal = Proposal("add-note", "reviewed")
        self.assertEqual(handle("blue", "reader", self.ticket, proposal, self.approvals), "note-authorized")
        self.assertEqual(handle("blue", "reader", self.ticket, proposal, self.approvals), "approval-required")
