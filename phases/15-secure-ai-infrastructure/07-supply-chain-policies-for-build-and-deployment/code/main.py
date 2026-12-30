"""Apply deployment policy to authenticated, normalized evidence records."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Evidence:
    artifact: str
    builder: str
    recipe: str
    passed_checks: frozenset[str]


def review(artifact: str, environment: str, evidence: Evidence) -> str:
    if environment not in {"staging", "production"}:
        return "unknown-environment"
    if evidence.artifact != artifact:
        return "artifact-mismatch"
    if (evidence.builder, evidence.recipe) != ("release-builder", "locked-v2"):
        return "build-policy-denied"
    required = {"inventory", "security-scan"}
    if environment == "production":
        required.add("production-approval")
    if not required <= evidence.passed_checks:
        return "missing-evidence"
    return "eligible"


if __name__ == "__main__":
    evidence = Evidence("digest-7", "release-builder", "locked-v2",
                        frozenset({"inventory", "security-scan"}))
    for environment, artifact in (("staging", "digest-7"), ("production", "digest-7"), ("staging", "digest-8")):
        print(f"{environment}/{artifact}: {review(artifact, environment, evidence)}")
