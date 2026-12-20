"""Parse a bounded model proposal as data, then authorize it independently."""
from dataclasses import dataclass
import json
import re

ACTIONS = {"read_ticket", "draft_reply"}
FIELDS = {"action", "ticket_id", "reason"}
MAX_JSON_BYTES = 2_048
MAX_REASON_CHARS = 200
TICKET_ID = re.compile(r"T-[0-9]{4}\Z")


@dataclass(frozen=True)
class Proposal:
    action: str
    ticket_id: str
    reason: str


@dataclass(frozen=True)
class CallerContext:
    allowed_actions: frozenset
    accessible_ticket_ids: frozenset


@dataclass(frozen=True)
class Decision:
    allowed: bool
    stage: str
    reason: str
    proposal: Proposal | None = None


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def _reject_constant(_value):
    raise ValueError("non-finite JSON number")


def parse_proposal(raw):
    """Validate syntax and the exact local contract; this does not authorize actions."""
    if not isinstance(raw, str):
        raise ValueError("output must be text")
    try:
        size = len(raw.encode("utf-8"))
    except UnicodeEncodeError as error:
        raise ValueError("output contains invalid Unicode") from error
    if size > MAX_JSON_BYTES:
        raise ValueError("output exceeds byte limit")
    try:
        value = json.loads(
            raw,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as error:
        raise ValueError("output is not valid JSON") from error
    if not isinstance(value, dict):
        raise ValueError("top-level object required")
    if set(value) != FIELDS:
        raise ValueError("required fields or additional properties are invalid")
    if any(not isinstance(value[field], str) for field in FIELDS):
        raise ValueError("all fields must be strings")
    if value["action"] not in ACTIONS:
        raise ValueError("action is not in the contract enum")
    if not TICKET_ID.fullmatch(value["ticket_id"]):
        raise ValueError("ticket_id has invalid format")
    if not value["reason"].strip() or len(value["reason"]) > MAX_REASON_CHARS:
        raise ValueError("reason must be non-empty and within its character limit")
    return Proposal(**value)


def evaluate_proposal(raw, caller):
    """Accept only schema-valid proposals that caller context independently permits."""
    try:
        proposal = parse_proposal(raw)
    except ValueError as error:
        return Decision(False, "schema", str(error))
    if proposal.action not in caller.allowed_actions:
        return Decision(False, "authorization", "action_not_allowed_for_caller", proposal)
    if proposal.ticket_id not in caller.accessible_ticket_ids:
        return Decision(False, "authorization", "ticket_not_authorized_for_caller", proposal)
    return Decision(True, "authorization", "authorized_proposal", proposal)


def main():
    caller = CallerContext(
        allowed_actions=frozenset({"read_ticket"}),
        accessible_ticket_ids=frozenset({"T-1042"}),
    )
    cases = {
        "valid_read": '{"action":"read_ticket","ticket_id":"T-1042","reason":"Answer the support question."}',
        "extra_field": '{"action":"read_ticket","ticket_id":"T-1042","reason":"Read ticket.","command":"other"}',
        "unauthorized_action": '{"action":"draft_reply","ticket_id":"T-1042","reason":"Prepare a reply."}',
        "unauthorized_ticket": '{"action":"read_ticket","ticket_id":"T-9999","reason":"Read ticket."}',
    }
    for name, raw in cases.items():
        decision = evaluate_proposal(raw, caller)
        print(f"{name}: {'ALLOW' if decision.allowed else 'BLOCK'} at {decision.stage} ({decision.reason})")
    print("No tool is executed; schema conformance is not authorization.")


if __name__ == "__main__":
    main()
