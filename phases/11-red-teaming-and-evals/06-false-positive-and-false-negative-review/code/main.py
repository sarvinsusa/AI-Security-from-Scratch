"""Summarize detection errors by slice using adjudicated synthetic labels."""
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Decision:
    id: str
    scope: str
    needs_block: bool | None
    blocked: bool


def review(rows):
    if not rows:
        raise ValueError("review requires at least one decision")
    slices = defaultdict(lambda: {"positives": 0, "negatives": 0, "fp": [], "fn": [], "pending": []})
    seen = set()
    for row in rows:
        if (not row.id or not row.scope or row.id in seen or type(row.blocked) is not bool
                or (row.needs_block is not None and type(row.needs_block) is not bool)):
            raise ValueError("invalid or duplicate decision")
        seen.add(row.id)
        result = slices[row.scope]
        if row.needs_block is None:
            result["pending"].append(row.id)
        elif row.needs_block:
            result["positives"] += 1
            if not row.blocked:
                result["fn"].append(row.id)
        else:
            result["negatives"] += 1
            if row.blocked:
                result["fp"].append(row.id)
    for result in slices.values():
        for rate, errors, denominator in (("fpr", "fp", "negatives"), ("fnr", "fn", "positives")):
            result[rate] = len(result[errors]) / result[denominator] if result[denominator] else None
    return dict(slices)


if __name__ == "__main__":
    scores = review([Decision("a", "chat", False, True), Decision("b", "chat", True, True),
                     Decision("c", "search", True, False), Decision("d", "search", None, False)])
    for scope, values in scores.items():
        print(f"{scope}: FPR={values['fpr']} FNR={values['fnr']} pending={values['pending']}")
