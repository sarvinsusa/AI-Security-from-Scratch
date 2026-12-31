"""Evaluate owned controls against deployment revisions and verification cadence."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Control:
    owner: str
    revision: str
    cadence: int


@dataclass(frozen=True)
class Check:
    revision: str
    tick: int
    passed: bool


def state(control: Control, latest: Check | None, now: int) -> str:
    if control.cadence <= 0:
        raise ValueError("cadence must be positive")
    if not control.owner.strip():
        return "unowned"
    if latest is None or latest.revision != control.revision:
        return "verification-required"
    if not 0 <= latest.tick <= now:
        raise ValueError("invalid verification time")
    if not latest.passed:
        return "failed"
    return "overdue" if now - latest.tick >= control.cadence else "current"


if __name__ == "__main__":
    control = Control("platform", "rev-7", 10)
    for label, check, tick in (
        ("before deadline", Check("rev-7", 4, True), 13),
        ("at deadline", Check("rev-7", 4, True), 14),
        ("previous revision", Check("rev-6", 13, True), 14),
    ):
        print(f"{label}: {state(control, check, tick)}")
