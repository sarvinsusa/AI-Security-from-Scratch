"""Require candidate-bound evidence when declared model behavior can change."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Card:
    release: str
    weights: str
    policy: str
    intended_use: str
    limitations: tuple[str, ...]


def review(previous, candidate, evaluated_releases):
    if (not all(isinstance(value, str) and value.strip() for value in (
            candidate.release, candidate.weights, candidate.policy, candidate.intended_use))
            or not candidate.limitations
            or any(not isinstance(item, str) or not item.strip() for item in candidate.limitations)):
        raise ValueError("require release identity, intended use, and explicit limitations")
    changed = tuple(field for field in ("weights", "policy", "intended_use", "limitations")
                    if getattr(previous, field) != getattr(candidate, field))
    if changed and previous.release == candidate.release:
        return changed, "require a new release ID"
    if candidate.release not in evaluated_releases:
        return changed, "require candidate evaluation"
    return changed, "review ready"


if __name__ == "__main__":
    baseline = Card("r1", "weights-a", "policy-a", "draft replies", ("English only",))
    candidate = replace(baseline, release="r2", policy="policy-b")
    print("with old evidence:", review(baseline, candidate, {"r1"}))
    print("with candidate evidence:", review(baseline, candidate, {"r2"}))
