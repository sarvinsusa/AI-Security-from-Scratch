"""Detect trusted prompt and retrieval policy decisions, not prompt text."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Trace:
    instruction_source: str
    disposition: str
    retrieved_cross_scope: bool = False
    admitted_to_context: bool = False


def detect(trace: Trace) -> tuple[str, ...]:
    if trace.instruction_source not in {"user", "document"}:
        raise ValueError("unsupported source")
    if trace.disposition not in {"allowed", "blocked", "not-applicable"}:
        raise ValueError("unsupported disposition")
    rules = []
    if trace.instruction_source == "document" and trace.disposition == "blocked":
        rules.append("DOCUMENT_INSTRUCTION_BLOCKED")
    if trace.retrieved_cross_scope and trace.admitted_to_context:
        rules.append("CROSS_SCOPE_CONTEXT")
    return tuple(rules)


if __name__ == "__main__":
    for label, trace in (
        ("normal context", Trace("document", "not-applicable", False, True)),
        ("quarantined instruction", Trace("document", "blocked")),
        ("out-of-scope context", Trace("document", "not-applicable", True, True)),
    ):
        print(f"{label}: {', '.join(detect(trace)) or 'no rule'}")
