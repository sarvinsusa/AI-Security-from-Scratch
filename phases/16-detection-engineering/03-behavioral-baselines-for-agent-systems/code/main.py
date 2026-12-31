"""Score per-workflow count deviations from reviewed baseline windows."""

from statistics import median


def assess(history: tuple[int, ...], current: int) -> str:
    if current < 0 or any(count < 0 for count in history):
        raise ValueError("operation counts cannot be negative")
    if len(history) < 5:
        return "insufficient-history"
    center = median(history)
    mad = median(abs(count - center) for count in history)
    return "above-baseline" if current > center + max(2, 3 * mad) else "within-baseline"


if __name__ == "__main__":
    for label, prior, count in (
        ("expected load", (2, 2, 2, 2, 20), 4),
        ("unusual load", (2, 2, 2, 2, 20), 5),
        ("new workflow", (1, 2), 5),
    ):
        print(f"{label}: {assess(prior, count)}")
