"""Route synthetic observations using evidence, boundary, and outcome."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    boundary: str
    outcome: str
    evidence_verified: bool


def classify(observation: Observation) -> tuple[str, str]:
    valid = {
        "retrieval": {"blocked", "context-admitted", "disclosed", "unknown"},
        "tool": {"blocked", "committed", "unknown"},
    }
    if observation.outcome not in valid.get(observation.boundary, set()):
        raise ValueError("unsupported boundary/outcome pair")
    if not observation.evidence_verified or observation.outcome == "unknown":
        return "suspected", "investigate"
    if observation.outcome == "blocked":
        return "prevented", "monitor"
    if observation.outcome == "context-admitted":
        return "internal-exposure", "contain-and-scope"
    return "confirmed-impact", "escalate"


if __name__ == "__main__":
    for observation in (
        Observation("retrieval", "blocked", True),
        Observation("retrieval", "context-admitted", True),
        Observation("retrieval", "disclosed", False),
        Observation("tool", "committed", True),
    ):
        state, route = classify(observation)
        print(f"{observation.outcome}: {state} -> {route}")
