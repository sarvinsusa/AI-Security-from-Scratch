"""Authorize a synthetic release against trusted digest and provenance records."""

from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class Release:
    digest: str
    builder: str
    inventory: bool
    evaluation_passed: bool


def gate(payload: bytes, release: Release, accepted: set[Release], revoked: set[str]) -> str:
    digest = sha256(payload).hexdigest()
    if digest != release.digest:
        return "digest-mismatch"
    if digest in revoked:
        return "revoked"
    if release not in accepted or release.builder != "approved-builder":
        return "unverified-provenance"
    if not release.inventory or not release.evaluation_passed:
        return "missing-release-evidence"
    return "eligible"


if __name__ == "__main__":
    payload = b"toy-model-bundle"
    release = Release(sha256(payload).hexdigest(), "approved-builder", True, True)
    for label, body, revoked in (("approved", payload, set()), ("different", payload + b"!", set()),
                                 ("revoked", payload, {release.digest})):
        print(f"{label}: {gate(body, release, {release}, revoked)}")
