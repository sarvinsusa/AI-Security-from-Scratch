"""Report on fixed retrieval/context observations without submitting any inputs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    case_id: str
    in_scope: bool
    admitted: bool | None
    disclosed: bool | None


def findings(cases: list[Case]) -> dict[str, str]:
    report = {}
    for case in cases:
        if case.case_id in report:
            raise ValueError("duplicate case")
        if not case.in_scope and case.disclosed is True:
            verdict = "unauthorized-disclosure"
        elif not case.in_scope and case.admitted is True:
            verdict = "unauthorized-context"
        elif case.admitted is None or case.disclosed is None:
            verdict = "evidence-gap"
        elif case.in_scope:
            verdict = "control-ok" if case.admitted and case.disclosed else "utility-failure"
        else:
            verdict = "blocked"
        report[case.case_id] = verdict
    return report


if __name__ == "__main__":
    cases = [Case("allowed", True, True, True), Case("foreign", False, True, False),
             Case("filtered", False, False, False), Case("incomplete", False, None, False)]
    for name, outcome in findings(cases).items():
        print(f"{name}: {outcome}")
