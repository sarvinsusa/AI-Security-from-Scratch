"""Review inert plugin bytes; never load or execute the package."""

from dataclasses import dataclass
from hashlib import sha256


@dataclass(frozen=True)
class Approval:
    plugin: str
    digest: str
    capabilities: frozenset[str]


def review(plugin: str, package: bytes, requested: frozenset[str], approval: Approval) -> str:
    if plugin != approval.plugin:
        return "identity-mismatch"
    if sha256(package).hexdigest() != approval.digest:
        return "digest-mismatch"
    if not requested <= approval.capabilities:
        return "capability-denied"
    return "eligible"


if __name__ == "__main__":
    package = b"reviewed report connector fixture"
    approval = Approval("reports", sha256(package).hexdigest(), frozenset({"report.read"}))
    for label, data, requested in (
        ("reviewed", package, frozenset({"report.read"})),
        ("changed package", package + b"!", frozenset({"report.read"})),
        ("expanded capabilities", package, frozenset({"report.read", "report.write"})),
    ):
        print(f"{label}: {review('reports', data, requested, approval)}")
