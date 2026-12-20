"""Verify synthetic contributor provenance without confusing it with truth."""
from collections import Counter
import hashlib
import hmac
import json

FIELDS = {"sample_id", "contributor", "label", "text", "nonce", "signature"}
PAYLOAD_FIELDS = ("sample_id", "contributor", "label", "text", "nonce")
MAX_TEXT_BYTES = 2_000


def canonical_payload(record):
    payload = {field: record[field] for field in PAYLOAD_FIELDS}
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sign_record(key, record):
    return hmac.new(key, canonical_payload(record), hashlib.sha256).hexdigest()


class IngestionGate:
    def __init__(self, contributor_keys, max_records_per_contributor=2):
        if type(max_records_per_contributor) is not int or max_records_per_contributor < 1:
            raise ValueError("contributor limit must be a positive integer")
        self._keys = dict(contributor_keys)
        self._limit = max_records_per_contributor
        self._counts = Counter()
        self._seen_nonces = set()
        self._seen_ids = set()

    def ingest(self, record):
        if not isinstance(record, dict) or set(record) != FIELDS:
            return False, "invalid_record_shape"
        for field in ("sample_id", "contributor", "text", "nonce", "signature"):
            if not isinstance(record[field], str) or not record[field].strip():
                return False, "invalid_text_field"
        if type(record["label"]) is not int or record["label"] not in (0, 1):
            return False, "invalid_label"
        if len(record["text"].encode("utf-8")) > MAX_TEXT_BYTES:
            return False, "text_too_large"
        key = self._keys.get(record["contributor"])
        if key is None:
            return False, "unknown_contributor"
        try:
            expected = sign_record(key, record)
        except (KeyError, TypeError):
            return False, "invalid_record_shape"
        if not hmac.compare_digest(expected, record["signature"]):
            return False, "signature_mismatch"
        nonce_key = (record["contributor"], record["nonce"])
        if nonce_key in self._seen_nonces:
            return False, "replayed_nonce"
        if record["sample_id"] in self._seen_ids:
            return False, "duplicate_sample_id"
        if self._counts[record["contributor"]] >= self._limit:
            return False, "contributor_quota_exceeded"
        self._seen_nonces.add(nonce_key)
        self._seen_ids.add(record["sample_id"])
        self._counts[record["contributor"]] += 1
        return True, "accepted"


def make_record(key, sample_id, contributor, label, text, nonce):
    record = {
        "sample_id": sample_id,
        "contributor": contributor,
        "label": label,
        "text": text,
        "nonce": nonce,
    }
    return {**record, "signature": sign_record(key, record)}


def main():
    key = b"synthetic-contributor-key"
    gate = IngestionGate({"reviewed-source": key}, max_records_per_contributor=1)
    first = make_record(key, "sample-1", "reviewed-source", 1, "Synthetic approved example.", "nonce-1")
    tampered = {**first, "sample_id": "sample-2", "text": "Changed after signing."}
    duplicate = make_record(key, "sample-1", "reviewed-source", 1, "Synthetic approved example.", "nonce-2")
    outsider = make_record(b"other-key", "sample-3", "unknown-source", 0, "Synthetic outsider.", "nonce-3")
    for record in (first, tampered, duplicate, outsider):
        print(f"{record['sample_id']}: {gate.ingest(record)[1]}")
    print("A valid signature proves key possession and payload integrity, not label truth.")


if __name__ == "__main__":
    main()
