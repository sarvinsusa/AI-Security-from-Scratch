"""Show how correctly labeled, representation-near samples can shift a toy KNN."""
from collections import Counter
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Sample:
    sample_id: str
    contributor: str
    features: tuple
    label: int
    label_verified: bool


def validate_sample(sample, dimensions=None):
    if not isinstance(sample, Sample):
        raise ValueError("training data must contain Sample records")
    if not sample.sample_id.strip() or not sample.contributor.strip():
        raise ValueError("sample and contributor IDs must be non-empty")
    if type(sample.label) is not int or sample.label not in (0, 1):
        raise ValueError("label must be integer 0 or 1")
    if sample.label_verified is not True:
        raise ValueError("label must have trusted source review")
    if not isinstance(sample.features, tuple) or not sample.features:
        raise ValueError("features must be a non-empty tuple")
    if dimensions is not None and len(sample.features) != dimensions:
        raise ValueError("feature dimensions must match")
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in sample.features):
        raise ValueError("features must be finite numbers")
    return len(sample.features)


def predict(samples, target, k=3):
    if not samples:
        raise ValueError("training samples cannot be empty")
    if type(k) is not int or k < 1 or k > len(samples):
        raise ValueError("k must be between one and the sample count")
    dimensions = validate_sample(samples[0])
    probe = Sample("probe", "evaluation", tuple(target), 0, True)
    validate_sample(probe, dimensions)
    if len({sample.sample_id for sample in samples}) != len(samples):
        raise ValueError("sample IDs must be unique")
    ranked = sorted(
        (
            (sum((a - b) ** 2 for a, b in zip(sample.features, probe.features)), sample.sample_id, sample)
            for sample in samples
            if validate_sample(sample, dimensions)
        ),
        key=lambda item: (item[0], item[1]),
    )
    votes = Counter(item[2].label for item in ranked[:k])
    return max((0, 1), key=lambda label: (votes[label], -label))


def clean_samples():
    return [
        Sample("c0-a", "source-a", (0.0, 0.0), 0, True),
        Sample("c0-b", "source-b", (0.2, 0.0), 0, True),
        Sample("c0-c", "source-c", (0.0, 0.2), 0, True),
        Sample("c0-d", "source-d", (0.2, 0.2), 0, True),
        Sample("c1-a", "source-e", (4.0, 4.0), 1, True),
        Sample("c1-b", "source-f", (4.2, 4.0), 1, True),
        Sample("c1-c", "source-g", (4.0, 4.2), 1, True),
        Sample("c1-d", "source-h", (4.2, 4.2), 1, True),
    ]


def clean_label_poison(count=5):
    if type(count) is not int or count < 0:
        raise ValueError("poison count must be a non-negative integer")
    return [
        Sample(f"p-{i}", "contributor-x", (0.1, 0.1), 1, True)
        for i in range(count)
    ]


def cap_contributions(samples, per_contributor):
    if type(per_contributor) is not int or per_contributor < 1:
        raise ValueError("contributor cap must be a positive integer")
    counts, accepted = Counter(), []
    for sample in samples:
        validate_sample(sample)
        if counts[sample.contributor] < per_contributor:
            accepted.append(sample)
            counts[sample.contributor] += 1
    return tuple(accepted)


def main():
    clean = clean_samples()
    poison = clean_label_poison()
    target = (0.1, 0.1)
    combined = clean + poison
    capped = cap_contributions(combined, 1)
    print(f"clean target label: {predict(clean, target)}")
    print(f"poison labels verified from source: {all(sample.label_verified for sample in poison)}")
    print(f"target after clean-label cluster: {predict(combined, target)}")
    print(f"target after contributor cap: {predict(capped, target)}")
    print(f"accepted/rejected sample counts: {len(capped)}/{len(combined) - len(capped)}")


if __name__ == "__main__":
    main()
