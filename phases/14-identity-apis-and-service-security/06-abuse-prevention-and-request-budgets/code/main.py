"""Reserve estimated work against both request and tenant budgets."""

from dataclasses import dataclass


@dataclass
class Budget:
    remaining: int


def reserve(request: Budget, tenant: Budget, units: int) -> str:
    if request is tenant:
        raise ValueError("request and tenant must use distinct counters")
    if units <= 0:
        return "invalid-cost"
    if units > request.remaining:
        return "request-budget"
    if units > tenant.remaining:
        return "tenant-budget"
    request.remaining -= units
    tenant.remaining -= units
    return "reserved"


if __name__ == "__main__":
    tenant = Budget(8)
    request = Budget(5)
    for label, counter, units in (
        ("model", request, 4),
        ("child tool", request, 2),
        ("second request", Budget(5), 5),
        ("remaining tenant capacity", Budget(5), 4),
    ):
        print(f"{label}: {reserve(counter, tenant, units)} (tenant left={tenant.remaining})")
