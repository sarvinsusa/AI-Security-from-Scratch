"""Gate a privacy data-flow inventory against destination-specific policy."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Flow:
    name: str
    destination: str
    data_class: str
    purpose: str
    retention_days: int
    owner: str
    evidence: str


# Key: destination, data class, approved purpose. Value: maximum days.
POLICY = {
    ("model", "redacted", "answer"): 0,
    ("telemetry", "metadata", "reliability"): 7,
    ("vault", "raw", "restore"): 1,
}


def review(flows, required, passed_checks):
    failures, seen = [], set()
    for flow in flows:
        if not flow.name or flow.name in seen:
            raise ValueError("flow IDs must be nonempty and unique")
        seen.add(flow.name)
        max_days = POLICY.get((flow.destination, flow.data_class, flow.purpose))
        if max_days is None:
            failures.append(f"{flow.name}: unapproved data flow")
        elif type(flow.retention_days) is not int or not 0 <= flow.retention_days <= max_days:
            failures.append(f"{flow.name}: retention outside policy")
        if not flow.owner.strip():
            failures.append(f"{flow.name}: missing owner")
        if not flow.evidence or passed_checks.get(flow.evidence) is not True:
            failures.append(f"{flow.name}: missing passing evidence")
    return failures + [f"{name}: missing flow" for name in sorted(required - seen)]


if __name__ == "__main__":
    approved = Flow("generate", "model", "redacted", "answer", 0, "model-team", "redaction-test")
    unsafe = Flow("debug", "telemetry", "raw", "reliability", 30, "ops-team", "trace-test")
    for name, inventory in (("approved", [approved]), ("with debug export", [approved, unsafe])):
        failures = review(inventory, {"generate"}, {"redaction-test": True})
        print(f"{name}: {'REVIEW' if failures else 'PASS'}")
        for failure in failures:
            print(" ", failure)
