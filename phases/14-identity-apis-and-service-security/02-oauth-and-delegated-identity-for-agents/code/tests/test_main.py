import unittest

from main import Delegation, authorize


class DelegationTest(unittest.TestCase):
    grant = Delegation("u", "a", "reports", frozenset({"read"}), 60)

    def check(self, **changes):
        request = dict(user="u", agent="a", service="reports", scope="read", now=59)
        return authorize(self.grant, **(request | changes))

    def test_expected_read(self):
        self.assertEqual(self.check(), "allowed")

    def test_audience_is_not_portable(self):
        self.assertEqual(self.check(service="billing"), "wrong-audience")

    def test_both_principals_are_bound(self):
        for changes in ({"agent": "other"}, {"user": "other"}):
            with self.subTest(changes=changes):
                self.assertEqual(self.check(**changes), "wrong-principal")

    def test_expiration_is_exclusive(self):
        self.assertEqual(self.check(now=60), "expired")

    def test_scope_does_not_imply_write(self):
        self.assertEqual(self.check(scope="write"), "missing-scope")
