"""Produce a bounded assurance summary over scoped and current evidence."""

from dataclasses import dataclass

CLAIMS = frozenset({"authorization", "monitoring", "recovery"})


@dataclass(frozen=True)
class Evidence:
    claim: str
    bundle: str
    expires: int
    accepted: bool


def summarize(bundle: str, evidence: list[Evidence], defeaters: set[str], now: int) -> dict[str, str]:
    if defeaters - CLAIMS:
        raise ValueError("unrecognized defeater scope")
    summary = {}
    for claim in sorted(CLAIMS):
        current = [item for item in evidence if (item.claim, item.bundle) == (claim, bundle)
                   and now < item.expires]
        if claim in defeaters:
            summary[claim] = "contested"
        elif len(current) == 1 and current[0].accepted:
            summary[claim] = "supported"
        else:
            summary[claim] = "evidence-gap"
    return summary


if __name__ == "__main__":
    evidence = [Evidence(claim, "bundle-7", expiry, True)
                for claim, expiry in (("authorization", 20), ("monitoring", 20), ("recovery", 10))]
    for claim, status in summarize("bundle-7", evidence, {"monitoring"}, 10).items():
        print(f"{claim}: {status}")
