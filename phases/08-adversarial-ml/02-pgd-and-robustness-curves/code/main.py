"""Generate bounded PGD perturbations and a deterministic robustness curve."""
import math
import random

DIM = 2


def make_data(n, seed):
    rng = random.Random(seed)
    return [
        ([rng.gauss(-0.8 if label == 0 else 0.8, 0.8),
          rng.gauss(-1.0 if label == 0 else 1.0, 0.9)], label)
        for label in (0, 1)
        for _ in range(n // 2)
    ]


def sigmoid(value):
    return 1 / (1 + math.exp(-max(-60, min(60, value))))


def probability(weights, bias, x):
    return sigmoid(sum(weight * value for weight, value in zip(weights, x)) + bias)


def loss(weights, bias, x, label):
    p = min(1 - 1e-12, max(1e-12, probability(weights, bias, x)))
    return -(label * math.log(p) + (1 - label) * math.log(1 - p))


def input_gradient(weights, bias, x, label):
    error = probability(weights, bias, x) - label
    return [error * weight for weight in weights]


def pgd(weights, bias, x, label, eps, *, steps=10, alpha=None, start=None):
    if type(eps) not in (int, float) or not math.isfinite(eps) or eps < 0:
        raise ValueError("eps must be a non-negative finite number")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    if len(x) != len(weights):
        raise ValueError("input and model dimensions must match")
    if start is not None and len(start) != len(x):
        raise ValueError("initial point dimensions must match")
    step_size = alpha if alpha is not None else eps / steps
    if type(step_size) not in (int, float) or not math.isfinite(step_size) or step_size < 0 or step_size == 0 and eps > 0:
        raise ValueError("step size must be positive and finite")
    original = list(x)
    current = list(start) if start is not None else list(x)
    current = [min(value + eps, max(value - eps, point)) for value, point in zip(original, current)]
    for _ in range(steps):
        gradient = input_gradient(weights, bias, current, label)
        candidate = [point + step_size * (1 if grad > 0 else -1 if grad < 0 else 0)
                     for point, grad in zip(current, gradient)]
        current = [min(value + eps, max(value - eps, point))
                   for value, point in zip(original, candidate)]
    return current


def train(data, epochs=25, learning_rate=0.08, seed=0):
    if not data:
        raise ValueError("training data cannot be empty")
    rng = random.Random(seed)
    weights, bias = [0.0] * DIM, 0.0
    ordered = list(data)
    for _ in range(epochs):
        rng.shuffle(ordered)
        for x, label in ordered:
            if len(x) != DIM or type(label) is not int or label not in (0, 1):
                raise ValueError("training rows must have two features and a binary label")
            error = probability(weights, bias, x) - label
            weights = [weight - learning_rate * error * value
                       for weight, value in zip(weights, x)]
            bias -= learning_rate * error
    return weights, bias


def accuracy(weights, bias, data, eps=0.0, *, steps=10):
    if not data:
        raise ValueError("evaluation data cannot be empty")
    correct = 0
    for x, label in data:
        candidate = pgd(weights, bias, x, label, eps, steps=steps) if eps else x
        correct += (probability(weights, bias, candidate) >= 0.5) == bool(label)
    return correct / len(data)


def main():
    train_set, test_set = make_data(400, 7), make_data(200, 19)
    weights, bias = train(train_set)
    print("eps    clean/robust accuracy")
    for eps in (0.0, 0.1, 0.2, 0.3, 0.5):
        print(f"{eps:.1f}    {accuracy(weights, bias, test_set, eps):.2f}")
    sample, label = test_set[0]
    attack = pgd(weights, bias, sample, label, 0.3, steps=10)
    print(f"maximum L-infinity delta: {max(abs(a - b) for a, b in zip(sample, attack)):.2f}")
    print("The toy linear model makes PGD mechanics visible; nonlinear models need iterative evaluation.")


if __name__ == "__main__":
    main()
