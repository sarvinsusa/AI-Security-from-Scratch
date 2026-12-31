"""Produce purpose-bound investigation views from a synthetic private record."""

import hmac
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Record:
    incident: str
    tenant: str
    subject: str
    outcome: str
    prompt: str


def share(record: Record, incident: str, role: str, purpose: str, key: bytes) -> dict[str, str]:
    if (role, purpose) not in {("responder", "correlate"), ("reviewer", "summary")}:
        raise PermissionError("unapproved investigation view")
    if incident != record.incident:
        raise PermissionError("wrong incident scope")
    if record.outcome not in {"allowed", "blocked", "unknown"}:
        raise ValueError("unsupported outcome")
    view = {"outcome": record.outcome}
    if role == "responder":
        if not key:
            raise ValueError("correlation key required")
        payload = json.dumps([incident, record.tenant, record.subject]).encode()
        view["subject_ref"] = hmac.digest(key, payload, "sha256").hex()
    return view


if __name__ == "__main__":
    record = Record("INC-42", "blue", "reader-7", "blocked", "private synthetic text")
    for role, purpose in (("responder", "correlate"), ("reviewer", "summary")):
        view = share(record, "INC-42", role, purpose, b"demo-only-key")
        print(f"{role}: {', '.join(sorted(view))}")
