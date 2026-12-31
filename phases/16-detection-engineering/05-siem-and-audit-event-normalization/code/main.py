"""Normalize versioned fixtures from authenticated producers to a bounded schema."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Audit:
    source: str
    event_id: str
    tenant: str
    time_ms: int
    outcome: str


SCHEMAS = {
    "gateway-v1": ("id", "tenant", "seconds", "decision", 1000, {"permit": "allow", "reject": "deny"}),
    "tool-v1": ("event", "org", "millis", "status", 1, {"allowed": "allow", "denied": "deny"}),
}


def normalize(source: str, row: dict[str, object]) -> Audit:
    if source not in SCHEMAS:
        raise ValueError("unsupported source")
    event, tenant, timestamp, decision, scale, outcomes = SCHEMAS[source]
    if row.keys() != {event, tenant, timestamp, decision}:
        raise ValueError("unexpected fields")
    event_id, tenant_id, time, outcome = row[event], row[tenant], row[timestamp], row[decision]
    if not (isinstance(event_id, str) and re.fullmatch(r"[a-z0-9-]{1,40}", event_id)
            and isinstance(tenant_id, str) and re.fullmatch(r"[a-z0-9-]{1,40}", tenant_id)):
        raise ValueError("invalid identifier")
    if type(time) is not int or not 0 <= time <= (2**63 - 1) // scale:
        raise ValueError("invalid time")
    if not isinstance(outcome, str) or outcome not in outcomes:
        raise ValueError("invalid outcome")
    return Audit(source, event_id, tenant_id, time * scale, outcomes[outcome])


if __name__ == "__main__":
    for source, row in (
        ("gateway-v1", {"id": "evt-1", "tenant": "blue", "seconds": 12, "decision": "reject"}),
        ("tool-v1", {"event": "evt-1", "org": "blue", "millis": 12501, "status": "allowed"}),
    ):
        event = normalize(source, row)
        print(f"{event.source}/{event.event_id}: {event.tenant} {event.time_ms}ms {event.outcome}")
