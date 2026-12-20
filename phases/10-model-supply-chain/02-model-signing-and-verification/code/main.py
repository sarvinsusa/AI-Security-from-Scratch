"""Authenticate a model artifact and its metadata with a shared HMAC key."""
import hashlib
import hmac
import json
import re


def canonical(statement):
    return json.dumps(statement, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sign_artifact(data, name, version, key_id, key):
    if (not isinstance(data, bytes)
            or any(not isinstance(value, str) or not value for value in (name, version, key_id))):
        raise ValueError("artifact bytes and nonempty identity fields are required")
    if not isinstance(key, bytes) or len(key) < 32:
        raise ValueError("HMAC key must contain at least 32 bytes")
    statement = {"artifact": name, "version": version, "sha256": hashlib.sha256(data).hexdigest()}
    return {"statement": statement, "key_id": key_id,
            "signature": hmac.new(key, canonical({"key_id": key_id, **statement}), hashlib.sha256).hexdigest()}


def verify_artifact(data, envelope, keyring):
    if (not isinstance(data, bytes) or not isinstance(envelope, dict)
            or set(envelope) != {"statement", "key_id", "signature"}):
        raise ValueError("invalid signature envelope")
    statement, key_id, signature = envelope["statement"], envelope["key_id"], envelope["signature"]
    if (not isinstance(statement, dict) or set(statement) != {"artifact", "version", "sha256"}
            or not isinstance(key_id, str) or not isinstance(signature, str)
            or not re.fullmatch(r"[0-9a-f]{64}", statement.get("sha256", ""))):
        raise ValueError("invalid signed statement")
    key = keyring.get(key_id)
    if key is None:
        raise ValueError("unknown signing key")
    expected = hmac.new(key, canonical({"key_id": key_id, **statement}), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise ValueError("signature verification failed")
    if not hmac.compare_digest(hashlib.sha256(data).hexdigest(), statement["sha256"]):
        raise ValueError("artifact digest mismatch")
    return statement


if __name__ == "__main__":
    weights = b"synthetic model weights v1"
    key = b"local teaching key - replace in production!!"
    envelope = sign_artifact(weights, "classifier", "1.0", "release-key-1", key)
    print("verified:", verify_artifact(weights, envelope, {"release-key-1": key})["artifact"])
    try:
        verify_artifact(weights + b" altered", envelope, {"release-key-1": key})
    except ValueError as error:
        print("altered artifact:", error)
