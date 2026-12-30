"""Check a release claim against required, digest-pinned evidence."""
import hashlib
from dataclasses import dataclass


@dataclass(frozen=True)
class Exhibit:
    claim: str
    artifact: str
    sha256: str
    passed: bool


def gaps(required_claims, artifact, manifest, files):
    if not required_claims or not artifact:
        raise ValueError("a release and a nonempty claim set are required")
    findings = {}
    for claim in sorted(required_claims):
        exhibit = manifest.get(claim)
        data = files.get(claim)
        if exhibit is None or data is None:
            findings[claim] = "missing exhibit"
        elif (exhibit.claim, exhibit.artifact) != (claim, artifact):
            findings[claim] = "wrong claim or artifact"
        elif hashlib.sha256(data).hexdigest() != exhibit.sha256:
            findings[claim] = "evidence digest mismatch"
        elif exhibit.passed is not True:
            findings[claim] = "claim not demonstrated"
    return findings


if __name__ == "__main__":
    data = b"synthetic isolation test passed"
    manifest = {"isolation": Exhibit("isolation", "r1", hashlib.sha256(data).hexdigest(), True)}
    for label, contents in (("original", data), ("altered", data + b"!")):
        print(f"{label}:", gaps({"isolation"}, "r1", manifest, {"isolation": contents}))
