"""Report changes between reviewed and current trust-boundary inventories."""

from dataclasses import dataclass


@dataclass(frozen=True, order=True)
class Flow:
    source: str
    destination: str
    data_class: str
    effect: str


def diff(reviewed: set[Flow], current: set[Flow]) -> tuple[list[Flow], list[Flow]]:
    return sorted(current - reviewed), sorted(reviewed - current)


if __name__ == "__main__":
    previous = {Flow("assistant", "reports", "internal", "read")}
    candidate = {Flow("assistant", "reports", "internal", "write")}
    added, removed = diff(previous, candidate)
    for label, flows in (("added", added), ("removed", removed)):
        for flow in flows:
            print(f"{label}: {flow.source} -> {flow.destination} [{flow.data_class}/{flow.effect}]")
