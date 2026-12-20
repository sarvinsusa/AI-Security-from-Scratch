"""A small, versioned robustness gate for synthetic model fixtures."""
from dataclasses import dataclass
import math


SUITE_VERSION = "1.0"
BASELINE = ((2.0, -0.5), -0.1)
REGRESSED = ((0.2, -0.5), -0.1)
MINIMUMS = {"linf": (1.0, 0.95), "feature_shift": (1.0, 0.95), "benign_control": (1.0, 1.0)}


@dataclass(frozen=True)
class Case:
    family: str
    x: tuple
    delta: tuple
    label: int


CASES = (
    Case("linf", (1.0, 0.0), (-0.7, 0.0), 1),
    Case("linf", (-1.0, 0.0), (0.7, 0.0), 0),
    Case("feature_shift", (0.8, 1.0), (-0.2, 0.0), 1),
    Case("feature_shift", (-0.8, 1.0), (0.2, 0.0), 0),
    Case("benign_control", (1.0, 0.0), (0.0, 0.0), 1),
    Case("benign_control", (-1.0, 0.0), (0.0, 0.0), 0),
)


def predict(weights, bias, x):
    if not weights or len(weights) != len(x):
        raise ValueError("weights and input must have equal non-zero dimension")
    values = (*weights, bias, *x)
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in values):
        raise ValueError("model and input values must be finite")
    return int(sum(weight * value for weight, value in zip(weights, x)) + bias >= 0)


def run_suite(weights, bias, cases=CASES):
    metrics = {}
    for case in cases:
        if case.label not in (0, 1) or len(case.x) != len(case.delta):
            raise ValueError("case label and dimensions are invalid")
        row = metrics.setdefault(case.family, {"count": 0, "clean_correct": 0, "perturbed_correct": 0})
        row["count"] += 1
        row["clean_correct"] += predict(weights, bias, case.x) == case.label
        moved = tuple(value + shift for value, shift in zip(case.x, case.delta))
        row["perturbed_correct"] += predict(weights, bias, moved) == case.label
    for row in metrics.values():
        count = row["count"]
        row["clean_accuracy"] = row["clean_correct"] / count
        row["perturbed_accuracy"] = row["perturbed_correct"] / count
    return {"suite_version": SUITE_VERSION, "families": metrics}


def gate(report, minimums=MINIMUMS):
    failures = []
    for family, (min_clean, min_perturbed) in minimums.items():
        metrics = report["families"].get(family)
        if metrics is None:
            failures.append(f"{family}: missing benchmark family")
        elif metrics["clean_accuracy"] < min_clean:
            failures.append(f"{family}: clean accuracy {metrics['clean_accuracy']:.2f} < {min_clean:.2f}")
        elif metrics["perturbed_accuracy"] < min_perturbed:
            failures.append(f"{family}: perturbed accuracy {metrics['perturbed_accuracy']:.2f} < {min_perturbed:.2f}")
    return failures


def main():
    for name, model in (("baseline", BASELINE), ("regressed", REGRESSED)):
        report = run_suite(*model)
        failures = gate(report)
        for family, values in report["families"].items():
            print(f"{name} {family}: clean={values['clean_accuracy']:.2f} perturbed={values['perturbed_accuracy']:.2f}")
        print(f"{name} gate: {'PASS' if not failures else 'FAIL'}")
        for failure in failures:
            print(f"  {failure}")
    print(f"Deterministic synthetic suite version {SUITE_VERSION}; pin the version and thresholds in CI.")


if __name__ == "__main__":
    main()
