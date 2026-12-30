"""Filter retrieval candidates and resolve tool targets under current policy."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Resource:
    tenant: str
    resource_id: str
    readers: frozenset[str]
    editors: frozenset[str]


def retrieve(resources: list[Resource], tenant: str, user: str) -> list[str]:
    return [
        resource.resource_id for resource in resources
        if resource.tenant == tenant and user in resource.readers
    ]


def may_edit(
    current: dict[tuple[str, str], Resource], tenant: str, user: str, resource_id: str
) -> bool:
    resource = current.get((tenant, resource_id))
    return (
        resource is not None
        and resource.tenant == tenant
        and resource.resource_id == resource_id
        and user in resource.editors
    )


if __name__ == "__main__":
    report = Resource("blue", "report", frozenset({"sam"}), frozenset({"sam"}))
    other = Resource("green", "report", frozenset({"sam"}), frozenset({"sam"}))
    current = {("blue", "report"): report}
    print(f"retrieved: {retrieve([report, other], 'blue', 'sam')}")
    print(f"edit before policy change: {may_edit(current, 'blue', 'sam', 'report')}")
    current["blue", "report"] = Resource("blue", "report", report.readers, frozenset())
    print(f"edit after policy change: {may_edit(current, 'blue', 'sam', 'report')}")
