"""Gate already authenticated inbound events against stored local correlations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    channel: str
    sender: str
    event_id: str
    correlation: str


@dataclass(frozen=True)
class Pending:
    channel: str
    sender: str
    expires_at: int


def accept(
    event: Event,
    pending: dict[str, Pending],
    seen: set[tuple[str, str, str]],
    now: int,
) -> str:
    key = (event.channel, event.sender, event.event_id)
    if key in seen:
        return "duplicate"
    expected = pending.get(event.correlation)
    if expected is None:
        return "no-pending-operation"
    if (event.channel, event.sender) != (expected.channel, expected.sender):
        return "wrong-context"
    if now >= expected.expires_at:
        return "expired"
    seen.add(key)
    del pending[event.correlation]
    return "accepted"


if __name__ == "__main__":
    pending = {"job-1": Pending("webhook", "processor", 30)}
    seen: set[tuple[str, str, str]] = set()
    for event in (
        Event("mcp", "processor", "event-1", "job-1"),
        Event("webhook", "processor", "event-1", "job-1"),
        Event("webhook", "processor", "event-1", "job-1"),
        Event("webhook", "processor", "event-2", "job-1"),
    ):
        print(f"{event.channel}/{event.event_id}: {accept(event, pending, seen, 29)}")
