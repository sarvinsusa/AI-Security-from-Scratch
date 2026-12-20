import hashlib
import unittest

from main import verify_snapshot


REVISION = "0123456789abcdef0123456789abcdef01234567"
FILES = {"config.json": b"config", "weights.safetensors": b"weights"}
PINS = {name: hashlib.sha256(data).hexdigest() for name, data in FILES.items()}


class HubPinTest(unittest.TestCase):
    def test_exact_snapshot_passes(self):
        self.assertEqual(verify_snapshot("org/model", REVISION, PINS, FILES)["files"], 2)

    def test_mutable_revision_rejected(self):
        with self.assertRaisesRegex(ValueError, "immutable"):
            verify_snapshot("org/model", "main", PINS, FILES)

    def test_changed_bytes_and_added_or_missing_file_rejected(self):
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            verify_snapshot("org/model", REVISION, PINS, {**FILES, "config.json": b"changed"})
        with self.assertRaisesRegex(ValueError, "file set"):
            verify_snapshot("org/model", REVISION, PINS, {"config.json": FILES["config.json"]})

    def test_path_traversal_and_bad_digest_rejected(self):
        with self.assertRaisesRegex(ValueError, "path"):
            verify_snapshot("org/model", REVISION, {"../weights": "0" * 64}, {"../weights": b"x"})
        with self.assertRaisesRegex(ValueError, "digest"):
            verify_snapshot("org/model", REVISION, {"weights": "bad"}, {"weights": b"x"})

    def test_repository_identity_is_validated(self):
        with self.assertRaisesRegex(ValueError, "owner/name"):
            verify_snapshot("model", REVISION, PINS, FILES)
