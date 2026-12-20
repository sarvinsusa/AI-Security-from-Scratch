"""Verify a downloaded snapshot against a repository, commit, and file pin."""
import hashlib
import re


def verify_snapshot(expected_repo, revision, expected_files, actual_files):
    if not isinstance(expected_repo, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", expected_repo):
        raise ValueError("repository must be owner/name")
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("revision must be a full immutable commit ID")
    if not isinstance(expected_files, dict) or not isinstance(actual_files, dict) or not expected_files or set(expected_files) != set(actual_files):
        raise ValueError("snapshot file set does not match pin")
    for path, expected in expected_files.items():
        if (not isinstance(path, str) or path.startswith("/") or "\\" in path
                or any(part in ("", ".", "..") for part in path.split("/"))):
            raise ValueError("unsafe snapshot path")
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise ValueError(f"{path}: invalid pinned digest")
        if not isinstance(actual_files[path], bytes):
            raise ValueError(f"{path}: snapshot content must be bytes")
        if hashlib.sha256(actual_files[path]).hexdigest() != expected:
            raise ValueError(f"{path}: digest mismatch")
    return {"repo": expected_repo, "revision": revision, "files": len(expected_files)}


if __name__ == "__main__":
    model = {"config.json": b'{"fixture":true}', "weights.safetensors": b"synthetic tensor bytes"}
    pin = {name: hashlib.sha256(data).hexdigest() for name, data in model.items()}
    result = verify_snapshot("course/model-fixture", "0123456789abcdef0123456789abcdef01234567", pin, model)
    print(f"verified {result['files']} pinned files from {result['repo']}@{result['revision'][:12]}")
    try:
        verify_snapshot("course/model-fixture", "main", pin, model)
    except ValueError as error:
        print("mutable reference:", error)
