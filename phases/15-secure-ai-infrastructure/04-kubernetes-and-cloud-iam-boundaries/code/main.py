"""Intersect a verified Kubernetes workload binding with a cloud resource grant."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Workload:
    cluster: str
    namespace: str
    account: str


BINDINGS = {Workload("prod-east", "serving", "worker"): "model-reader"}
GRANTS = {("model-reader", "read", "verified-models")}


def authorize(workload: Workload, audience: str, action: str, resource: str) -> str:
    if audience != "cloud-exchange":
        return "wrong-audience"
    role = BINDINGS.get(workload)
    if role is None:
        return "unbound-workload"
    if (role, action, resource) not in GRANTS:
        return "permission-denied"
    return "allowed"


if __name__ == "__main__":
    workload = Workload("prod-east", "serving", "worker")
    for candidate, action, resource in (
        (workload, "read", "verified-models"),
        (Workload("staging", "serving", "worker"), "read", "verified-models"),
        (workload, "write", "verified-models"),
    ):
        print(f"{candidate.cluster}/{action}/{resource}: "
              f"{authorize(candidate, 'cloud-exchange', action, resource)}")
