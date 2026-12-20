import copy
import unittest

from main import sign_artifact, verify_artifact


KEY = b"local teaching key - replace in production!!"


class SigningTest(unittest.TestCase):
    def setUp(self):
        self.data = b"fixed model bytes"
        self.envelope = sign_artifact(self.data, "model", "v1", "key-a", KEY)

    def test_authentic_artifact_verifies(self):
        self.assertEqual(verify_artifact(self.data, self.envelope, {"key-a": KEY})["version"], "v1")

    def test_changed_bytes_fail(self):
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            verify_artifact(self.data + b"!", self.envelope, {"key-a": KEY})

    def test_changed_metadata_fails_signature(self):
        changed = copy.deepcopy(self.envelope)
        changed["statement"]["version"] = "v2"
        with self.assertRaisesRegex(ValueError, "signature"):
            verify_artifact(self.data, changed, {"key-a": KEY})

    def test_unknown_key_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "unknown"):
            verify_artifact(self.data, self.envelope, {})

    def test_short_key_and_malformed_envelope_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "32 bytes"):
            sign_artifact(self.data, "m", "v1", "key-a", b"short")
        with self.assertRaisesRegex(ValueError, "envelope"):
            verify_artifact(self.data, {"signature": "0"}, {"key-a": KEY})
