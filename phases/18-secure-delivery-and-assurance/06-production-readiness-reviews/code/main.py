"""Check production evidence scoped to one bundle and decision window."""

from dataclasses import dataclass

REQUIRED = frozenset({"on-call", "recovery", "telemetry"})


@dataclass(frozen=True)
class Evidence:
    control: str
    bundle: str
    owner: str
    issued: int
    expires: int
    passed: bool


def review(bundle: str, evidence: list[Evidence], now: int) -> tuple[str, ...]:
    ready = {item.control for item in evidence if item.bundle == bundle and item.owner.strip()
             and item.issued <= now < item.expires and item.passed}
    return tuple(sorted(REQUIRED - ready))


if __name__ == "__main__":
    evidence = [Evidence(control, "bundle-7", "platform", 0, expiry, True)
                for control, expiry in (("on-call", 30), ("recovery", 10), ("telemetry", 30))]
    for tick in (9, 10):
        print(f"tick {tick}: {', '.join(review('bundle-7', evidence, tick)) or 'ready for review'}")
