"""Check independently accepted remediation records; run no red-team actions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Retest:
    finding: str
    bundle: str
    reviewer: str
    blocked: bool
    approved_use_works: bool


def review(finding: str, bundle: str, owner: str, retest: Retest, accepted: set[Retest]) -> str:
    if (finding, bundle) != (retest.finding, retest.bundle):
        return "wrong-scope"
    if not retest.reviewer.strip() or retest.reviewer == owner or retest not in accepted:
        return "unverified-retest"
    if not retest.blocked or not retest.approved_use_works:
        return "retest-failed"
    return "ready-for-closure-review"


if __name__ == "__main__":
    fixed = Retest("F-12", "bundle-7", "reviewer", True, True)
    deny_all = Retest("F-12", "bundle-7", "reviewer", True, False)
    for label, bundle, retest in (
        ("old evidence", "bundle-8", fixed), ("deny all", "bundle-7", deny_all),
        ("verified fix", "bundle-7", fixed),
    ):
        print(f"{label}: {review('F-12', bundle, 'engineer', retest, {fixed, deny_all})}")
