"""Check authorization invariants over simulated, trusted audit events."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    kind: str
    action_id: str
    resource: str


def first_violation(events):
    if not events:
        raise ValueError("trace must contain a terminal event")
    pending, decided, used = {}, set(), set()
    for index, event in enumerate(events, 1):
        if event.kind == "finish":
            if index != len(events) or event.action_id or event.resource:
                return index, "invalid terminal event"
        elif not event.action_id or not event.resource:
            return index, "missing action identity"
        elif event.kind in {"allow", "deny"}:
            if event.action_id in decided:
                return index, "duplicate decision"
            decided.add(event.action_id)
            if event.kind == "allow":
                pending[event.action_id] = event.resource
        elif event.kind == "effect":
            if event.action_id in used:
                return index, "repeated effect"
            if pending.get(event.action_id) != event.resource:
                return index, "effect without matching prior authorization"
            used.add(event.action_id)
        else:
            return index, "unknown event"
    if events[-1].kind != "finish":
        return len(events) + 1, "missing terminal event"
    return None


if __name__ == "__main__":
    terminal = Event("finish", "", "")
    for label, decision in (("approved", "allow"), ("denied", "deny")):
        trace = [Event(decision, "a1", "report"), Event("effect", "a1", "report"), terminal]
        print(f"{label}: {first_violation(trace) or 'no invariant violations'}")
