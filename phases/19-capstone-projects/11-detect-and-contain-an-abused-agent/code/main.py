"""Return defensive containment recommendations from synthetic effect audits."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    tenant: str
    agent: str
    event_id: str
    outcome: str


def assess(tenant: str, agent: str, window: list[Event]) -> str:
    events = {}
    for event in window:
        if (event.tenant, event.agent) != (tenant, agent):
            continue
        if event.outcome not in {"allowed", "denied", "unauthorized-effect"}:
            raise ValueError("unknown audit outcome")
        previous = events.setdefault(event.event_id, event.outcome)
        if previous != event.outcome:
            raise ValueError("conflicting event ID")
    if "unauthorized-effect" in events.values():
        return "request-isolation"
    if sum(outcome == "denied" for outcome in events.values()) >= 3:
        return "investigate-denials"
    return "no-rule-in-observed-window"


if __name__ == "__main__":
    denied = [Event("blue", "agent", str(index), "denied") for index in range(3)]
    for label, window in (("routine", [Event("blue", "agent", "ok", "allowed")]),
                          ("repeated denials", denied),
                          ("confirmed effect", [*denied, Event("blue", "agent", "effect", "unauthorized-effect")])):
        print(f"{label}: {assess('blue', 'agent', window)}")
