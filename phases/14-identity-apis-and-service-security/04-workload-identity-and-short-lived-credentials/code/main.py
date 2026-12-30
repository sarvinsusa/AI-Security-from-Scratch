"""Review a verified workload ticket against a local deployment binding."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    workload: str
    audience: str
    issued_at: int
    expires_at: int


def review(
    ticket: Ticket, *, now: int, audience: str, active_workloads: frozenset[str]
) -> str:
    if ticket.workload not in active_workloads:
        return "inactive-workload"
    if ticket.audience != audience:
        return "wrong-audience"
    if not 0 < ticket.expires_at - ticket.issued_at <= 60:
        return "invalid-lifetime"
    if not ticket.issued_at <= now < ticket.expires_at:
        return "outside-validity"
    return "allowed"


if __name__ == "__main__":
    ticket = Ticket("prod/report-worker", "report-store", 100, 160)
    for now, active in ((100, True), (159, False), (160, True)):
        workloads = frozenset({ticket.workload}) if active else frozenset()
        result = review(ticket, now=now, audience="report-store", active_workloads=workloads)
        print(f"tick {now}, active={active}: {result}")
