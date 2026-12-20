"""Audit membership signals in fixed, synthetic confidence snapshots."""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Result:
    true_positive: int
    false_positive: int
    true_negative: int
    false_negative: int

    @property
    def tpr(self):
        return self.true_positive / (self.true_positive + self.false_negative)

    @property
    def fpr(self):
        return self.false_positive / (self.false_positive + self.true_negative)

    @property
    def advantage(self):
        return self.tpr - self.fpr


def evaluate(members, nonmembers, threshold):
    for group in (members, nonmembers, (threshold,)):
        if not group or any(type(s) not in (int, float) or not isfinite(s) or not 0 <= s <= 1
                            for s in group):
            raise ValueError("both cohorts and the threshold require confidence scores in [0, 1]")
    tp = sum(s >= threshold for s in members)
    fp = sum(s >= threshold for s in nonmembers)
    return Result(tp, fp, len(nonmembers) - fp, len(members) - tp)


if __name__ == "__main__":
    snapshots = {
        "baseline": ((.99, .96, .94, .91, .73), (.95, .79, .68, .62, .51)),
        "lower separation": ((.95, .93, .86, .74, .60), (.94, .91, .85, .70, .55)),
    }
    for name, cohorts in snapshots.items():
        score = evaluate(*cohorts, threshold=.90)
        print(f"{name}: TPR={score.tpr:.2f} FPR={score.fpr:.2f} advantage={score.advantage:.2f}")
