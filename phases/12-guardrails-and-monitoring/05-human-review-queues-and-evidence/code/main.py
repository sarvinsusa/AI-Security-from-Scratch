"""Make a review decision only on the exact evidence assigned to a reviewer."""
import hashlib
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Ticket:
    submitter: str
    digest: str
    deadline: int
    reviewer: str
    decision: str | None = None


def submit(submitter, reviewer, evidence, deadline):
    if not submitter or not reviewer or reviewer == submitter:
        raise ValueError("require an independent assigned reviewer")
    if not isinstance(evidence, bytes) or not 1 <= len(evidence) <= 4096:
        raise ValueError("require bounded evidence bytes")
    if type(deadline) is not int or deadline <= 0:
        raise ValueError("invalid deadline")
    return Ticket(submitter, hashlib.sha256(evidence).hexdigest(), deadline, reviewer)


def resolve(ticket, actor, evidence, now, decision):
    if actor != ticket.reviewer:
        raise PermissionError("not the assigned reviewer")
    if ticket.decision is not None:
        raise ValueError("ticket already resolved")
    if type(now) is not int or not 0 <= now < ticket.deadline:
        raise ValueError("review window expired or invalid")
    if (not isinstance(evidence, bytes) or not 1 <= len(evidence) <= 4096
            or hashlib.sha256(evidence).hexdigest() != ticket.digest):
        raise ValueError("evidence changed")
    if decision not in ("approve", "reject"):
        raise ValueError("invalid review decision")
    return replace(ticket, decision=decision)


if __name__ == "__main__":
    evidence = b"synthetic evidence: policy required human review"
    ticket = submit("operator", "analyst", evidence, 120)
    print("initial decision:", ticket.decision)
    print("review decision:", resolve(ticket, "analyst", evidence, 119, "reject").decision)
    try:
        resolve(ticket, "analyst", b"replacement evidence", 119, "approve")
    except ValueError as error:
        print("different evidence:", error)
