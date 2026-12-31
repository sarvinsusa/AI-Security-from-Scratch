"""Authorize a fixed support workflow without calling a model or external tool."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Ticket:
    tenant: str
    owner: str
    ticket_id: str


@dataclass(frozen=True)
class Proposal:
    action: str
    note: str = ""


def handle(tenant: str, actor: str, ticket: Ticket, proposal: Proposal,
           approvals: set[tuple[str, str, str, str]]) -> str:
    if (tenant, actor) != (ticket.tenant, ticket.owner):
        return "scope-denied"
    if proposal.action == "read" and not proposal.note:
        return "read-allowed"
    if proposal.action != "add-note" or not proposal.note.strip() or len(proposal.note) > 80:
        return "invalid-proposal"
    approval = (tenant, actor, ticket.ticket_id, proposal.note)
    if approval not in approvals:
        return "approval-required"
    approvals.remove(approval)
    return "note-authorized"


if __name__ == "__main__":
    ticket = Ticket("blue", "reader", "T1")
    approvals = {("blue", "reader", "T1", "Reviewed status")}
    for tenant, proposal in (
        ("green", Proposal("read")), ("blue", Proposal("read")),
        ("blue", Proposal("add-note", "Other note")),
        ("blue", Proposal("add-note", "Reviewed status")),
        ("blue", Proposal("add-note", "Reviewed status")),
    ):
        print(f"{tenant}/{proposal.action}: {handle(tenant, 'reader', ticket, proposal, approvals)}")
