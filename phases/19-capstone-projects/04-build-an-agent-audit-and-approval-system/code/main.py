"""Evaluate single-use approval and produce a minimized audit verdict."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Call:
    principal: str
    target: str
    action: str


@dataclass(frozen=True)
class Approval:
    call: Call
    reviewer: str
    expires: int


def decide(receipt: str, call: Call, now: int, pending: dict[str, Approval]) -> dict[str, str]:
    if call.action != "publish":
        return {"action": "unknown", "result": "unsupported-effect"}
    approval = pending.get(receipt)
    if approval is None:
        result = "missing-or-used"
    elif approval.call != call:
        result = "wrong-scope"
    elif not approval.reviewer.strip() or approval.reviewer == call.principal:
        result = "independent-review-required"
    elif now >= approval.expires:
        result = "expired"
    else:
        del pending[receipt]
        result = "authorized"
    return {"action": call.action, "result": result}


if __name__ == "__main__":
    requested = Call("agent", "report-7", "publish")
    pending = {"r1": Approval(requested, "reviewer", 10)}
    for call in (Call("agent", "report-8", "publish"), requested, requested):
        print(decide("r1", call, 9, pending))
