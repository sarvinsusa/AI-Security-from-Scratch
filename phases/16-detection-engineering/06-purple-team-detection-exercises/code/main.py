"""Assess fixed tabletop observations; no actions are dispatched."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Exercise:
    run: str
    case: str
    start: int
    deadline: int
    rule: str | None


@dataclass(frozen=True)
class Observation:
    run: str
    case: str
    tick: int
    rule: str


def assess(exercise: Exercise, observations: list[Observation]) -> str:
    if exercise.start > exercise.deadline:
        raise ValueError("invalid exercise window")
    related = [item for item in observations
               if (item.run, item.case) == (exercise.run, exercise.case) and item.tick >= exercise.start]
    timely = [item for item in related if item.tick <= exercise.deadline]
    if exercise.rule is None:
        return "unexpected-alert" if timely else "quiet-control"
    if any(item.rule == exercise.rule for item in timely):
        return "observed"
    if any(item.rule == exercise.rule for item in related):
        return "late"
    return "missing"


if __name__ == "__main__":
    observations = [Observation("run-1", "policy-denial", 3, "DENIAL"),
                    Observation("run-1", "telemetry-gap", 8, "GAP")]
    for case, rule in (("policy-denial", "DENIAL"), ("telemetry-gap", "GAP"), ("routine", None)):
        print(f"{case}: {assess(Exercise('run-1', case, 0, 5, rule), observations)}")
