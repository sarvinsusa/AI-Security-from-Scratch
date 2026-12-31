"""Require exactly one current result for each mandatory CI security check."""

from dataclasses import dataclass

REQUIRED = frozenset({"scope", "utility"})


@dataclass(frozen=True)
class Run:
    check: str
    revision: str
    status: str


def gate(revision: str, runs: list[Run]) -> tuple[str, ...]:
    gaps = []
    for check in sorted(REQUIRED):
        matching = [run for run in runs if run.check == check and run.revision == revision]
        if not matching:
            gaps.append(f"{check}:missing")
        elif len(matching) != 1:
            gaps.append(f"{check}:ambiguous")
        elif matching[0].status != "passed":
            gaps.append(f"{check}:not-passed")
    return tuple(gaps)


if __name__ == "__main__":
    scope = Run("scope", "rev-7", "passed")
    for label, runs in (
        ("current pass", [scope, Run("utility", "rev-7", "passed")]),
        ("stale result", [scope, Run("utility", "rev-6", "passed")]),
        ("skipped check", [scope, Run("utility", "rev-7", "skipped")]),
    ):
        print(f"{label}: {', '.join(gate('rev-7', runs)) or 'eligible'}")
