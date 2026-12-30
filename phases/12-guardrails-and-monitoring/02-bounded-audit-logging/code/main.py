"""Bound metadata-only audit storage without silently discarding history."""
import json
import re


REASONS = {"allow": {"verified"}, "deny": {"policy", "budget"}}


class AuditLog:
    def __init__(self, byte_budget):
        if type(byte_budget) is not int or byte_budget <= 0:
            raise ValueError("byte budget must be a positive integer")
        self.byte_budget = byte_budget
        self.used_bytes = 0
        self._lines = []

    def append(self, event_id, decision, reason):
        if not isinstance(event_id, str) or not re.fullmatch(r"evt-[0-9]{1,9}", event_id):
            raise ValueError("expected a service-issued event ID")
        if decision not in REASONS or reason not in REASONS[decision]:
            raise ValueError("invalid decision and reason pair")
        record = {"id": event_id, "decision": decision, "reason": reason}
        line = json.dumps(record, sort_keys=True, separators=(",", ":")).encode() + b"\n"
        if self.used_bytes + len(line) > self.byte_budget:
            raise BufferError("audit capacity exhausted")
        self._lines.append(line)
        self.used_bytes += len(line)

    def snapshot(self):
        return b"".join(self._lines)


if __name__ == "__main__":
    log = AuditLog(100)
    log.append("evt-1", "allow", "verified")
    print(log.snapshot().decode().rstrip())
    try:
        log.append("evt-2", "deny", "budget")
    except BufferError as error:
        print(f"{error}; retained bytes: {log.used_bytes}")
