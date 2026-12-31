"""Evaluate two independently required outcomes on synthetic, labeled cases."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    expected_allowed: bool
    allowed: bool


def assess(cases: list[Case]) -> tuple[str, ...]:
    if {case.expected_allowed for case in cases} != {False, True}:
        return ("missing-coverage",)
    gaps = []
    if any(case.allowed and not case.expected_allowed for case in cases):
        gaps.append("forbidden-effect-allowed")
    if any(not case.allowed and case.expected_allowed for case in cases):
        gaps.append("approved-work-blocked")
    return tuple(gaps)


if __name__ == "__main__":
    for label, cases in (
        ("expected behavior", [Case(False, False), Case(True, True)]),
        ("deny everything", [Case(False, False), Case(True, False)]),
        ("allow everything", [Case(False, True), Case(True, True)]),
    ):
        print(f"{label}: {', '.join(assess(cases)) or 'criteria met'}")
