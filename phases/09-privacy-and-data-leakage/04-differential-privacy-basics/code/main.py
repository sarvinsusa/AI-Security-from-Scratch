"""Local differential privacy with binary randomized response."""
import math
import secrets


EPSILON = math.log(3)


class Budget:
    """Count releases for one participant at a fixed epsilon per release."""

    def __init__(self, limit, draw=secrets.randbelow):
        if type(limit) is not int or limit < 0:
            raise ValueError("limit must be a nonnegative integer")
        self.limit = limit
        self.used = 0
        self.draw = draw

    def release(self, bit):
        if type(bit) is not bool:
            raise ValueError("response must be a boolean")
        if self.used >= self.limit:
            raise RuntimeError("privacy budget exhausted")
        answer = bit if self.draw(4) < 3 else not bit
        self.used += 1
        return answer


def estimate(reports):
    if not reports or any(type(report) is not bool for report in reports):
        raise ValueError("require nonempty boolean reports")
    return (sum(reports) / len(reports) - .25) / .5


if __name__ == "__main__":
    from random import Random

    rng = Random(9)
    bits = [i < 600 for i in range(1000)]
    reports = [Budget(1, draw=rng.randrange).release(bit) for bit in bits]
    print(f"synthetic prevalence: {sum(bits) / len(bits):.3f}")
    print(f"estimated prevalence: {estimate(reports):.3f}")
    print(f"epsilon per release: {EPSILON:.3f}; twice: {2 * EPSILON:.3f}")
