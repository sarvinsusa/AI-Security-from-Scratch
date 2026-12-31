"""Score a local tabletop against verified, scoped milestones."""

from dataclasses import dataclass

DEADLINES = {"triage": 5, "isolate": 10, "preserve": 20}


@dataclass(frozen=True)
class Observation:
    run: str
    action: str
    tick: int
    verified: bool


def score(run: str, observations: list[Observation]) -> dict[str, str]:
    results = {}
    for action, deadline in DEADLINES.items():
        times = [item.tick for item in observations
                 if item.run == run and item.action == action and item.verified and item.tick >= 0]
        results[action] = "missing" if not times else "timely" if min(times) <= deadline else "late"
    return results


if __name__ == "__main__":
    observations = [Observation("run-1", "triage", 5, True), Observation("run-1", "isolate", 11, True),
                    Observation("run-1", "preserve", 15, False)]
    for action, outcome in score("run-1", observations).items():
        print(f"{action}: {outcome}")
