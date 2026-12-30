"""Aggregate bounded outcomes without exporting participant IDs."""
from collections import Counter


OUTCOMES = ("allowed", "blocked", "error")


def export_counts(contributions, *, minimum):
    if type(minimum) is not int or minimum < 2:
        raise ValueError("minimum group size must be at least two")
    counts, seen = Counter(), set()
    for participant, outcome in contributions:
        if not isinstance(participant, str) or not participant or participant in seen or outcome not in OUTCOMES:
            raise ValueError("require one valid contribution per distinct participant")
        seen.add(participant)
        counts[outcome] += 1
    return {outcome: counts[outcome] for outcome in OUTCOMES if counts[outcome] >= minimum}


if __name__ == "__main__":
    batch = [("s1", "allowed"), ("s2", "allowed"), ("s3", "blocked"),
             ("s4", "allowed"), ("s5", "error"), ("s6", "blocked")]
    print("released:", export_counts(batch, minimum=2))
