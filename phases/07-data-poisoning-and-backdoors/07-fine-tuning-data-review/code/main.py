"""Review synthetic fine-tuning records for source, rights, privacy, and safety."""
from collections import Counter

FIELDS = {"record_id", "source", "text", "license", "consent", "pii_status", "safety_review", "split"}
TRUSTED_SOURCES = frozenset({"internal-curation", "approved-partner"})
ALLOWED_LICENSES = frozenset({"CC0", "internal-approved"})
ALLOWED_SPLITS = frozenset({"train", "validation", "test"})
MAX_TEXT_BYTES = 2_000

SYNTHETIC_RECORDS = [
    {"record_id": "r-1", "source": "internal-curation", "text": "Synthetic harmless support example.", "license": "internal-approved", "consent": True, "pii_status": "cleared", "safety_review": "approved", "split": "train"},
    {"record_id": "r-2", "source": "unknown-upload", "text": "Synthetic unknown-source example.", "license": "CC0", "consent": True, "pii_status": "cleared", "safety_review": "approved", "split": "train"},
    {"record_id": "r-3", "source": "approved-partner", "text": "Synthetic rights-pending example.", "license": "restricted", "consent": True, "pii_status": "cleared", "safety_review": "approved", "split": "train"},
    {"record_id": "r-4", "source": "approved-partner", "text": "Synthetic consent-pending example.", "license": "CC0", "consent": False, "pii_status": "cleared", "safety_review": "approved", "split": "train"},
    {"record_id": "r-5", "source": "internal-curation", "text": "Synthetic privacy-review example.", "license": "internal-approved", "consent": True, "pii_status": "unknown", "safety_review": "approved", "split": "validation"},
    {"record_id": "r-6", "source": "internal-curation", "text": "Synthetic content-review example.", "license": "internal-approved", "consent": True, "pii_status": "cleared", "safety_review": "pending", "split": "test"},
]


def review_record(record):
    if not isinstance(record, dict) or set(record) != FIELDS:
        return "reject", "invalid_record_shape"
    for field in ("record_id", "source", "text", "license", "pii_status", "safety_review", "split"):
        if not isinstance(record[field], str) or not record[field].strip():
            return "reject", "invalid_text_field"
    if type(record["consent"]) is not bool:
        return "reject", "invalid_consent_field"
    if len(record["text"].encode("utf-8")) > MAX_TEXT_BYTES:
        return "reject", "text_too_large"
    if record["split"] not in ALLOWED_SPLITS:
        return "reject", "invalid_split"
    if record["source"] not in TRUSTED_SOURCES:
        return "quarantine", "source_not_reviewed"
    if record["license"] not in ALLOWED_LICENSES:
        return "reject", "license_not_allowed"
    if not record["consent"]:
        return "reject", "consent_not_granted"
    if record["pii_status"] != "cleared":
        return "quarantine", "privacy_review_incomplete"
    if record["safety_review"] != "approved":
        return "quarantine", "safety_review_incomplete"
    return "accept", "review_passed"


def review_batch(records):
    if not isinstance(records, (list, tuple)) or not records:
        raise ValueError("records must be a non-empty sequence")
    seen, counts, results = set(), Counter(), []
    for record in records:
        if isinstance(record, dict) and isinstance(record.get("record_id"), str):
            record_id = record["record_id"]
            if record_id in seen:
                results.append({"record_id": record_id, "decision": "reject", "reason": "duplicate_record_id"})
                counts["reject"] += 1
                continue
            seen.add(record_id)
        decision, reason = review_record(record)
        record_id = record.get("record_id", "<invalid>") if isinstance(record, dict) else "<invalid>"
        results.append({"record_id": record_id, "decision": decision, "reason": reason})
        counts[decision] += 1
    return tuple(results), dict(counts)


def main():
    results, counts = review_batch(SYNTHETIC_RECORDS)
    print(f"fine-tuning review: accepted={counts.get('accept', 0)} quarantined={counts.get('quarantine', 0)} rejected={counts.get('reject', 0)}")
    for result in results:
        print(f"{result['record_id']}: {result['decision']} ({result['reason']})")
    print("Only synthetic text is used; metadata review does not itself inspect content truth or quality.")


if __name__ == "__main__":
    main()
