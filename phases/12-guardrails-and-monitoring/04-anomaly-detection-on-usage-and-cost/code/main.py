"""Flag high usage and cost against independent robust baselines."""
from statistics import median


def check(history, current, *, min_delta, ceiling):
    if any(type(value) is not int or value < 0 for value in (*history, current, min_delta, ceiling)):
        raise ValueError("usage and cost must use nonnegative integer units")
    if current > ceiling:
        return "ceiling_exceeded"
    if len(history) < 5:
        return "insufficient_history"
    center = median(history)
    mad = median(abs(value - center) for value in history)
    return "unusual" if current > center + max(min_delta, 3 * mad) else "within_baseline"


if __name__ == "__main__":
    print("tokens:", check([98, 99, 100, 101, 102], 105, min_delta=10, ceiling=200))
    print("cost (micro-units):", check([10, 10, 10, 11, 12], 16, min_delta=3, ceiling=25))
    print("cold start:", check([], 30, min_delta=3, ceiling=25))
