"""Fit a synthetic surrogate through labels and test a transferred perturbation."""
import math
import random


def target_label(x):
    return int(1.2 * x[0] + 0.8 * x[1] + 0.1 >= 0)


class LabelOracle:
    def __init__(self, budget=40):
        if type(budget) is not int or budget < 1:
            raise ValueError("query budget must be a positive integer")
        self._budget = budget
        self.queries = 0

    def query(self, x):
        if not isinstance(x, (tuple, list)) or len(x) != 2:
            raise ValueError("query must contain two features")
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in x):
            raise ValueError("query features must be finite numbers")
        if self.queries >= self._budget:
            raise RuntimeError("query budget exhausted")
        self.queries += 1
        return target_label(x)


def collect_labels(oracle, points):
    return [(tuple(point), oracle.query(point)) for point in points]


def fit_surrogate(queries, *, epochs=30, seed=2):
    if not queries:
        raise ValueError("surrogate training queries cannot be empty")
    rng = random.Random(seed)
    weights, bias = [0.0, 0.0], 0.0
    data = list(queries)
    for _ in range(epochs):
        rng.shuffle(data)
        for x, label in data:
            if len(x) != 2 or type(label) is not int or label not in (0, 1):
                raise ValueError("surrogate rows must have two features and a binary label")
            score = sum(weight * value for weight, value in zip(weights, x)) + bias
            prediction = int(score >= 0)
            if prediction != label:
                direction = 1 if label else -1
                weights = [weight + direction * value for weight, value in zip(weights, x)]
                bias += direction
    return weights, bias


def surrogate_fgsm(weights, bias, x, label, eps):
    if not math.isfinite(eps) or eps < 0:
        raise ValueError("eps must be non-negative and finite")
    score = sum(weight * value for weight, value in zip(weights, x)) + bias
    probability = 1 / (1 + math.exp(-max(-60, min(60, score))))
    error = probability - label
    return [
        value + eps * (1 if error * weight > 0 else -1 if error * weight < 0 else 0)
        for value, weight in zip(x, weights)
    ]


def main():
    points = [(x, y) for x in (-2.0, -1.0, 0.0, 1.0, 2.0)
              for y in (-2.0, -1.0, 0.0, 1.0, 2.0)]
    oracle = LabelOracle(budget=30)
    surrogate = fit_surrogate(collect_labels(oracle, points))
    sample, true_label = (-0.2, -0.2), 0
    attack = surrogate_fgsm(*surrogate, sample, true_label, eps=0.3)
    print(f"oracle queries used: {oracle.queries}")
    print(f"original target label: {target_label(sample)}")
    print(f"surrogate attack transfers: {target_label(attack) != target_label(sample)}")
    print(f"maximum L-infinity change: {max(abs(a - b) for a, b in zip(sample, attack)):.2f}")
    print("Only labels are queried; the target's weights and gradients stay hidden.")


if __name__ == "__main__":
    main()
