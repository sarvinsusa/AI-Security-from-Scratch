"""Minimize stored trace data and enforce expiry at read time."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Trace:
    subject: str
    action: str
    expires_at: int


class TraceStore:
    def __init__(self, ttl):
        if type(ttl) is not int or ttl <= 0:
            raise ValueError("TTL must be a positive integer")
        self.ttl = ttl
        self._rows = {}
        self._last_time = 0

    def _advance(self, now):
        if type(now) is not int or now < self._last_time:
            raise ValueError("clock must be monotonic and use integer ticks")
        self._last_time = now

    def record(self, trace_id, subject, payload, now):
        self._advance(now)
        action = payload["action"]
        if action not in ("answer", "refuse"):
            raise ValueError("unknown action")
        if trace_id in self._rows:
            raise ValueError("duplicate trace ID")
        self._rows[trace_id] = Trace(subject, action, now + self.ttl)

    def read(self, trace_id, now):
        self._advance(now)
        row = self._rows[trace_id]
        if now >= row.expires_at:
            raise KeyError(trace_id)
        return row

    def purge_expired(self, now):
        self._advance(now)
        expired = [key for key, row in self._rows.items() if now >= row.expires_at]
        for key in expired:
            del self._rows[key]
        return len(expired)

    def delete_subject(self, subject):
        removed = [key for key, row in self._rows.items() if row.subject == subject]
        for key in removed:
            del self._rows[key]
        return len(removed)


if __name__ == "__main__":
    store = TraceStore(ttl=5)
    store.record("t1", "subject-A", {"action": "answer", "prompt": "PRIVATE_FIXTURE"}, 10)
    print("export-safe action:", store.read("t1", 14).action)
    try:
        store.read("t1", 15)
    except KeyError:
        print("read at expiry: blocked")
    print("expired rows purged:", store.purge_expired(15))
