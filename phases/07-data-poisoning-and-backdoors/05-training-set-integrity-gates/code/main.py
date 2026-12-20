"""Gate a synthetic training release on a trusted digest and structural checks."""
import copy
import hashlib
import json

ROW_FIELDS = {"sample_id", "group_id", "split", "label", "text"}
MANIFEST_FIELDS = {"release_id", "schema_version", "row_count", "dataset_sha256"}
SPLITS = {"train", "validation", "test"}

APPROVED_ROWS = [
    {"sample_id": "tr-1", "group_id": "person-a", "split": "train", "label": 0, "text": "synthetic deny request"},
    {"sample_id": "tr-2", "group_id": "person-b", "split": "train", "label": 1, "text": "synthetic allow request"},
    {"sample_id": "va-1", "group_id": "person-c", "split": "validation", "label": 0, "text": "synthetic deny account"},
    {"sample_id": "va-2", "group_id": "person-d", "split": "validation", "label": 1, "text": "synthetic allow account"},
    {"sample_id": "te-1", "group_id": "person-e", "split": "test", "label": 0, "text": "synthetic reject access"},
    {"sample_id": "te-2", "group_id": "person-f", "split": "test", "label": 1, "text": "synthetic approve access"},
]


def canonical_rows(rows):
    return json.dumps(rows, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def rows_digest(rows):
    return hashlib.sha256(canonical_rows(rows)).hexdigest()


TRUSTED_MANIFEST = {
    "release_id": "toy-release-v1",
    "schema_version": 1,
    "row_count": len(APPROVED_ROWS),
    "dataset_sha256": rows_digest(APPROVED_ROWS),
}


def validate_rows(rows):
    if not isinstance(rows, list) or not rows:
        return False, "rows_must_be_nonempty_list"
    ids, groups_by_split, content_by_split, labels = set(), {}, {}, set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != ROW_FIELDS:
            return False, "invalid_row_shape"
        if any(not isinstance(row[field], str) or not row[field].strip() for field in ("sample_id", "group_id", "split", "text")):
            return False, "invalid_text_field"
        if row["split"] not in SPLITS:
            return False, "invalid_split"
        if type(row["label"]) is not int or row["label"] not in (0, 1):
            return False, "invalid_label"
        if len(row["text"].encode("utf-8")) > 2_000:
            return False, "text_too_large"
        if row["sample_id"] in ids:
            return False, "duplicate_sample_id"
        ids.add(row["sample_id"])
        labels.add(row["label"])
        groups_by_split.setdefault(row["group_id"], set()).add(row["split"])
        content = row["text"].strip().casefold()
        content_by_split.setdefault(content, set()).add(row["split"])
    if labels != {0, 1}:
        return False, "class_coverage_incomplete"
    if any(len(splits) > 1 for splits in groups_by_split.values()):
        return False, "group_leaks_across_splits"
    if any(len(splits) > 1 for splits in content_by_split.values()):
        return False, "exact_content_leaks_across_splits"
    return True, "structure_valid"


def verify_release(rows, manifest):
    if not isinstance(manifest, dict) or set(manifest) != MANIFEST_FIELDS:
        return False, "invalid_manifest_shape"
    if (
        not isinstance(manifest["release_id"], str)
        or type(manifest["schema_version"]) is not int
        or type(manifest["row_count"]) is not int
        or not isinstance(manifest["dataset_sha256"], str)
    ):
        return False, "invalid_manifest_types"
    if manifest != TRUSTED_MANIFEST:
        return False, "manifest_not_trusted"
    valid, reason = validate_rows(rows)
    if not valid:
        return False, reason
    if not isinstance(rows, list) or len(rows) != manifest["row_count"]:
        return False, "row_count_mismatch"
    if rows_digest(rows) != manifest["dataset_sha256"]:
        return False, "dataset_digest_mismatch"
    return True, "release_accepted"


def main():
    rows = copy.deepcopy(APPROVED_ROWS)
    valid, reason = verify_release(rows, TRUSTED_MANIFEST)
    print(f"approved release: {valid} ({reason})")
    changed = copy.deepcopy(rows)
    changed[0]["text"] = "modified after release"
    valid, reason = verify_release(changed, TRUSTED_MANIFEST)
    print(f"modified release: {valid} ({reason})")
    print(f"manifest row count: {TRUSTED_MANIFEST['row_count']}")
    print("A matching digest proves snapshot integrity, not data quality or safety.")


if __name__ == "__main__":
    main()
