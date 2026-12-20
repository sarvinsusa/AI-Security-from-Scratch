"""Compare an exact linear L-infinity certificate with sampled robustness."""
import math
import random


def logit(weights, bias, x):
    if len(weights) != len(x) or not weights:
        raise ValueError("weights and input must have equal non-zero dimension")
    if any(type(value) not in (int, float) or not math.isfinite(value) for value in (*weights, bias, *x)):
        raise ValueError("model and input values must be finite")
    return sum(weight * value for weight, value in zip(weights, x)) + bias


def predict(weights, bias, x):
    return int(logit(weights, bias, x) >= 0)


def certify_linf(weights, bias, x, label, eps):
    if type(label) is not int or label not in (0, 1):
        raise ValueError("label must be integer 0 or 1")
    if type(eps) not in (int, float) or not math.isfinite(eps) or eps < 0:
        raise ValueError("eps must be non-negative and finite")
    score = logit(weights, bias, x)
    if predict(weights, bias, x) != label:
        return {"certified": False, "margin": 0.0, "required_margin": eps * sum(abs(w) for w in weights)}
    margin = score if label == 1 else -score
    required = eps * sum(abs(weight) for weight in weights)
    return {"certified": margin > required, "margin": margin, "required_margin": required}


def sampled_robust_rate(weights, bias, x, label, eps, *, samples=100, seed=0):
    if type(label) is not int or label not in (0, 1):
        raise ValueError("label must be integer 0 or 1")
    if type(samples) is not int or samples < 1:
        raise ValueError("samples must be a positive integer")
    if type(eps) not in (int, float) or not math.isfinite(eps) or eps < 0:
        raise ValueError("eps must be non-negative and finite")
    rng, stable = random.Random(seed), 0
    for _ in range(samples):
        perturbed = [value + rng.uniform(-eps, eps) for value in x]
        stable += predict(weights, bias, perturbed) == label
    return stable / samples


def main():
    weights, bias, eps = (1.0, -0.5), 0.1, 0.2
    safe, vulnerable = (1.5, 0.0), (0.1, 0.0)
    for name, point in (("wide-margin", safe), ("near-boundary", vulnerable)):
        certificate = certify_linf(weights, bias, point, predict(weights, bias, point), eps)
        empirical = sampled_robust_rate(weights, bias, point, predict(weights, bias, point), eps, samples=200)
        print(f"{name}: certified={certificate['certified']} margin={certificate['margin']:.2f} bound={certificate['required_margin']:.2f} sampled={empirical:.2f}")
    print("A certificate covers every allowed perturbation for this linear model; sampling only probes selected points.")


if __name__ == "__main__":
    main()
