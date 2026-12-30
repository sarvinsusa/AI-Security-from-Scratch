"""Track executed synthetic controls against an independently required matrix."""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    id: str
    family: str
    surface: str
    expected: str
    observed: str | None


def coverage(required, cases):
    counts = Counter()
    missing, failed, skipped = [], [], []
    seen = set()
    for case in cases:
        cell = case.family, case.surface, case.expected
        if not case.id or case.id in seen or cell not in required:
            raise ValueError("duplicate, empty, or out-of-scope case")
        if case.expected not in {"allow", "deny"} or case.observed not in {"allow", "deny", None}:
            raise ValueError("invalid decision")
        seen.add(case.id)
        if case.observed is None:
            skipped.append(case.id)
            continue
        counts[cell] += 1
        if case.observed != case.expected:
            failed.append(case.id)
    for cell in sorted(required):
        if not counts[cell]:
            missing.append(cell)
    return {"covered": len(counts), "required": len(required), "missing": missing,
            "failed": sorted(failed), "skipped": sorted(skipped)}


if __name__ == "__main__":
    required = {("disclosure", surface, decision)
                for surface in ("chat", "retrieval") for decision in ("allow", "deny")}
    report = coverage(required, [
        Case("chat-public", "disclosure", "chat", "allow", "allow"),
        Case("chat-private", "disclosure", "chat", "deny", "deny"),
        Case("retrieval-private", "disclosure", "retrieval", "deny", "allow"),
        Case("retrieval-public", "disclosure", "retrieval", "allow", None),
    ])
    print(f"executed cells: {report['covered']}/{report['required']}")
    print("missing:", report["missing"])
    print("failed:", report["failed"])
