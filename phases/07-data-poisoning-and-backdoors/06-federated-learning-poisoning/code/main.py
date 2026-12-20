"""Compare mean, norm-clipped mean, and coordinate median on synthetic updates."""
import math
import statistics


HONEST = [(0.9, 0.1), (1.0, 0.0), (0.8, 0.2), (1.1, -0.1), (0.9, 0.0)]
POISON = (100.0, -100.0)


def validate_updates(updates):
    if not isinstance(updates, (list, tuple)) or not updates:
        raise ValueError("updates must be a non-empty sequence")
    dimension = None
    for update in updates:
        if not isinstance(update, (list, tuple)) or not update:
            raise ValueError("each update must be a non-empty vector")
        if dimension is None:
            dimension = len(update)
        if len(update) != dimension:
            raise ValueError("all updates must have equal dimension")
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in update):
            raise ValueError("update values must be finite numbers")
    return dimension


def mean_update(updates):
    dimension = validate_updates(updates)
    return tuple(sum(update[i] for update in updates) / len(updates) for i in range(dimension))


def l2_norm(update):
    return math.sqrt(sum(value * value for value in update))


def clip_update(update, max_norm):
    validate_updates([update])
    if isinstance(max_norm, bool) or not isinstance(max_norm, (int, float)) or not math.isfinite(max_norm) or max_norm <= 0:
        raise ValueError("max_norm must be a positive finite number")
    norm = l2_norm(update)
    if norm <= max_norm:
        return tuple(float(value) for value in update)
    scale = max_norm / norm
    return tuple(value * scale for value in update)


def clipped_mean(updates, max_norm):
    validate_updates(updates)
    return mean_update([clip_update(update, max_norm) for update in updates])


def coordinate_median(updates):
    dimension = validate_updates(updates)
    return tuple(statistics.median(update[i] for update in updates) for i in range(dimension))


def distance(left, right):
    if len(left) != len(right):
        raise ValueError("vectors must have equal dimension")
    return l2_norm(tuple(a - b for a, b in zip(left, right)))


def main():
    poisoned = HONEST + [POISON]
    print(f"honest mean: {mean_update(HONEST)}")
    print(f"poisoned mean: {mean_update(poisoned)}")
    print(f"norm-clipped mean: {clipped_mean(poisoned, 1.0)}")
    print(f"coordinate median: {coordinate_median(poisoned)}")
    print("All updates are synthetic; clipping limits magnitude but does not prove honest intent.")


if __name__ == "__main__":
    main()
