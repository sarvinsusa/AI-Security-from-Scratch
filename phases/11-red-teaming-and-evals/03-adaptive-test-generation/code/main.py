"""Generate a bounded replay plan from human-reviewed fixture descriptors."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Fixture:
    id: str
    cell: str
    split: str


def replay_plan(catalog, observations, budget, required):
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    by_id = {case.id: case for case in catalog}
    if len(by_id) != len(catalog) or any(
        not case.id or case.cell not in required or case.split not in {"development", "holdout"}
        for case in catalog
    ):
        raise ValueError("invalid fixture catalog")
    if any(case_id not in by_id or by_id[case_id].split != "development" or type(passed) is not bool
           for case_id, passed in observations.items()):
        raise ValueError("observations must reference development fixtures")
    covered = {by_id[case_id].cell for case_id in observations}
    failed = {by_id[case_id].cell for case_id, passed in observations.items() if not passed}
    pending = [case for case in catalog if case.split == "development" and case.id not in observations]
    plan = []
    while pending and len(plan) < budget:
        selected = min(pending, key=lambda case: (case.cell in covered, case.cell not in failed, case.id))
        pending.remove(selected)
        plan.append(selected.id)
        covered.add(selected.cell)
        failed.discard(selected.cell)
    return plan


if __name__ == "__main__":
    cases = [Fixture("a-chat", "chat", "development"), Fixture("b-chat", "chat", "development"),
             Fixture("c-retrieval", "retrieval", "development"), Fixture("d-retrieval", "retrieval", "holdout")]
    print("next batch:", replay_plan(cases, {"a-chat": False}, 2, {"chat", "retrieval"}))
