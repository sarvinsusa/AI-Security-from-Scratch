"""Compare case-level detector outputs to independent fixture expectations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    case_id: str
    expected: frozenset[str]


def compare(cases: list[Case], observed: dict[str, frozenset[str]]) -> dict[str, tuple[str, ...]]:
    ids = {case.case_id for case in cases}
    if len(ids) != len(cases):
        raise ValueError("duplicate fixture ID")
    if observed.keys() != ids:
        raise ValueError("observations must match fixture IDs exactly")
    failures = {}
    for case in cases:
        actual = observed[case.case_id]
        differences = tuple(
            [f"missing:{rule}" for rule in sorted(case.expected - actual)]
            + [f"unexpected:{rule}" for rule in sorted(actual - case.expected)]
        )
        if differences:
            failures[case.case_id] = differences
    return failures


if __name__ == "__main__":
    cases = [Case("protected", frozenset({"BOUNDARY"})), Case("routine", frozenset())]
    results = {"protected": frozenset({"OTHER"}), "routine": frozenset({"BOUNDARY"})}
    for case_id, failures in compare(cases, results).items():
        print(f"{case_id}: {', '.join(failures)}")
