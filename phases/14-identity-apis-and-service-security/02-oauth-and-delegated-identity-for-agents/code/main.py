"""Evaluate claims already verified by a trusted identity adapter; not an OAuth server."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Delegation:
    subject: str
    actor: str
    audience: str
    scopes: frozenset[str]
    expires_at: int


def authorize(
    grant: Delegation, *, user: str, agent: str, service: str, scope: str, now: int
) -> str:
    if grant.audience != service:
        return "wrong-audience"
    if grant.subject != user or grant.actor != agent:
        return "wrong-principal"
    if now >= grant.expires_at:
        return "expired"
    if scope not in grant.scopes:
        return "missing-scope"
    return "allowed"


if __name__ == "__main__":
    grant = Delegation("analyst", "assistant", "reports", frozenset({"read"}), 60)
    for scope, now in (("read", 59), ("publish", 59), ("read", 60)):
        result = authorize(grant, user="analyst", agent="assistant",
                           service="reports", scope=scope, now=now)
        print(f"{scope} at {now}: {result}")
