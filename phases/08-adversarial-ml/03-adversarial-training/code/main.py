"""Train against projected gradient attacks and compare clean/robust accuracy."""
import math
import random

DIM = 8
STRONG = 2


def make_data(n, seed):
    rng = random.Random(seed)
    rows = []
    for label in (0, 1):
        direction = 1 if label else -1
        for _ in range(n // 2):
            x = [rng.gauss(direction * 0.9, 0.9) for _ in range(STRONG)]
            x.extend(rng.gauss(direction * 0.12, 1.0) for _ in range(DIM - STRONG))
            rows.append((x, label))
    return rows


def sigmoid(value):
    return 1 / (1 + math.exp(-max(-60, min(60, value))))


def probability(weights, bias, x):
    return sigmoid(sum(weight * value for weight, value in zip(weights, x)) + bias)


def pgd(weights, bias, x, label, eps, steps=5):
    if not math.isfinite(eps) or eps < 0:
        raise ValueError("eps must be non-negative and finite")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be positive")
    original, current = list(x), list(x)
    alpha = eps / steps
    for _ in range(steps):
        error = probability(weights, bias, current) - label
        gradient = [error * weight for weight in weights]
        candidate = [value + alpha * (1 if grad > 0 else -1 if grad < 0 else 0)
                     for value, grad in zip(current, gradient)]
        current = [min(value + eps, max(value - eps, attacked))
                   for value, attacked in zip(original, candidate)]
    return current


def train(data, *, adv_eps=0.0, attack_steps=5, epochs=25, learning_rate=0.035, seed=3):
    if not data:
        raise ValueError("training data cannot be empty")
    rng, weights, bias = random.Random(seed), [0.0] * DIM, 0.0
    ordered = list(data)
    for _ in range(epochs):
        rng.shuffle(ordered)
        for x, label in ordered:
            if len(x) != DIM or type(label) is not int or label not in (0, 1):
                raise ValueError("training rows require eight features and a binary label")
            training_x = pgd(weights, bias, x, label, adv_eps, attack_steps) if adv_eps else x
            error = probability(weights, bias, training_x) - label
            weights = [weight - learning_rate * error * value
                       for weight, value in zip(weights, training_x)]
            bias -= learning_rate * error
    return weights, bias


def accuracy(weights, bias, data, eps=0.0, steps=10):
    if not data:
        raise ValueError("evaluation data cannot be empty")
    correct = 0
    for x, label in data:
        candidate = pgd(weights, bias, x, label, eps, steps) if eps else x
        correct += (probability(weights, bias, candidate) >= 0.5) == bool(label)
    return correct / len(data)


def main():
    train_set, test_set = make_data(400, 4), make_data(200, 21)
    standard = train(train_set)
    robust = train(train_set, adv_eps=0.3, attack_steps=5)
    print("eps    standard  adversarially-trained")
    for eps in (0.0, 0.2, 0.3, 0.5):
        print(f"{eps:.1f}    {accuracy(*standard, test_set, eps):.2f}      {accuracy(*robust, test_set, eps):.2f}")
    print("Training and evaluation are synthetic; training strength is not a certificate.")


if __name__ == "__main__":
    main()
