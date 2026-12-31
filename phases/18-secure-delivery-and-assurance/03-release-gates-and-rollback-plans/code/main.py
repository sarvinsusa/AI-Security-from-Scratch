"""Review fixed release and rollback evidence without deploying anything."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Release:
    bundle: str
    schema: int


def decide(candidate: Release, tested: Release, fallback: Release, revoked: set[str],
           observed_samples: int, boundary_failures: int) -> str:
    if observed_samples < 0 or not 0 <= boundary_failures <= observed_samples:
        raise ValueError("invalid canary counts")
    rollback_ready = (
        candidate.bundle != fallback.bundle and candidate.schema == fallback.schema
        and fallback.bundle not in revoked
    )
    if boundary_failures:
        return "request-rollback" if rollback_ready else "contain-and-escalate"
    if candidate != tested or candidate.bundle in revoked:
        return "hold-candidate"
    if not rollback_ready:
        return "hold-rollback-plan"
    return "eligible-to-promote" if observed_samples >= 10 else "observe"


if __name__ == "__main__":
    new, old = Release("bundle-7", 3), Release("bundle-6", 3)
    for label, count, failures, revoked in (
        ("small canary", 4, 0, set()), ("clean canary", 10, 0, set()),
        ("boundary failure", 4, 1, set()), ("revoked fallback", 4, 1, {"bundle-6"}),
    ):
        print(f"{label}: {decide(new, new, old, revoked, count, failures)}")
