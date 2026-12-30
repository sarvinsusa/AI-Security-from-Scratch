import unittest

from main import review


class EgressTest(unittest.TestCase):
    def test_approved_set(self):
        self.assertEqual(review("models.example", 443, ("192.0.2.5", "192.0.2.6")), "allowed")

    def test_exact_host_and_port(self):
        self.assertEqual(review("other.models.example", 443, ("192.0.2.5",)), "destination-denied")
        self.assertEqual(review("models.example", 80, ("192.0.2.5",)), "destination-denied")

    def test_all_addresses_must_be_in_range(self):
        self.assertEqual(review("models.example", 443, ("192.0.2.5", "198.51.100.7")), "address-denied")

    def test_empty_resolution_denied(self):
        self.assertEqual(review("models.example", 443, ()), "unresolved")

    def test_malformed_address_denied(self):
        self.assertEqual(review("models.example", 443, ("not-an-ip",)), "invalid-address")
