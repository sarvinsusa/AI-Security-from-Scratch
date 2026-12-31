import unittest

from main import capture, verify


class EvidenceTest(unittest.TestCase):
    def test_identical_copy_verifies_without_storing_body_in_manifest(self):
        body = b"synthetic-private-text"
        manifest = capture("INC-42", "prompt", "r1", body)
        self.assertTrue(verify(manifest, "INC-42", "prompt", "r1", body))
        self.assertNotIn(body.decode(), repr(manifest))

    def test_equal_length_change_fails(self):
        manifest = capture("INC-42", "tool", "r1", b"abc")
        self.assertFalse(verify(manifest, "INC-42", "tool", "r1", b"abd"))

    def test_valid_bytes_do_not_transfer_across_incidents(self):
        manifest = capture("INC-42", "gateway", "r1", b"abc")
        self.assertFalse(verify(manifest, "INC-43", "gateway", "r1", b"abc"))

    def test_source_and_record_are_bound(self):
        manifest = capture("INC-42", "tool", "r1", b"abc")
        self.assertFalse(verify(manifest, "INC-42", "gateway", "r1", b"abc"))
        self.assertFalse(verify(manifest, "INC-42", "tool", "r2", b"abc"))

    def test_unrecognized_source_is_not_collected(self):
        with self.assertRaises(ValueError):
            capture("INC-42", "unknown", "r1", b"")
