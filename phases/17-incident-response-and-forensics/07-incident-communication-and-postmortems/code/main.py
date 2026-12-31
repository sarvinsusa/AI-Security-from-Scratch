"""Check evidence-linked updates and tracked corrective actions for readiness."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    statement: str
    evidence_ref: str


@dataclass(frozen=True)
class Action:
    action_id: str
    owner: str
    due_tick: int
    verification_ref: str = ""


def review(claims: tuple[Claim, ...], unknowns: tuple[str, ...], actions: tuple[Action, ...],
           accepted_claims: set[Claim], accepted_checks: set[tuple[str, str]], now: int) -> str:
    if not claims or any(not claim.statement.strip() or not claim.evidence_ref.strip()
                         or claim not in accepted_claims for claim in claims):
        return "unverified-claim"
    if any(not item.strip() for item in unknowns):
        return "invalid-unknown"
    if not actions or len({action.action_id for action in actions}) != len(actions):
        return "invalid-actions"
    if any(not action.action_id.strip() or not action.owner.strip() or action.due_tick < 0
           for action in actions):
        return "invalid-actions"
    pending = [action for action in actions if not action.verification_ref.strip() or
               (action.action_id, action.verification_ref) not in accepted_checks]
    if any(action.due_tick <= now for action in pending):
        return "overdue-action"
    return "follow-up-open" if pending or unknowns else "ready-for-closure-review"


if __name__ == "__main__":
    claim = Claim("Retrieval was isolated.", "evt-7")
    for label, unknowns, action in (
        ("initial", ("External impact under review.",), Action("restrict", "platform", 5)),
        ("deadline", (), Action("restrict", "platform", 4)),
        ("verified", (), Action("restrict", "platform", 4, "test-3")),
    ):
        result = review((claim,), unknowns, (action,), {claim}, {("restrict", "test-3")}, 4)
        print(f"{label}: {result}")
