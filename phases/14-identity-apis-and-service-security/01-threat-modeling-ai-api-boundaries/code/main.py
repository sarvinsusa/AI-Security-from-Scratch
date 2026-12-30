"""Check a synthetic API boundary inventory against a local control profile."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Boundary:
    source: str
    destination: str
    crosses_tenant_scope: bool = False
    has_external_effect: bool = False
    controls: frozenset[str] = frozenset()


def review(boundary: Boundary) -> tuple[str, ...]:
    required = {"authenticated-caller", "bounded-input"}
    if boundary.crosses_tenant_scope:
        required.add("resource-authorization")
    if boundary.has_external_effect:
        required.update({"effect-authorization", "effect-audit"})
    return tuple(sorted(required - boundary.controls))


if __name__ == "__main__":
    baseline = frozenset({"authenticated-caller", "bounded-input"})
    for edge in (
        Boundary("client", "gateway", controls=baseline),
        Boundary("gateway", "retriever", crosses_tenant_scope=True, controls=baseline),
        Boundary("agent", "tool", has_external_effect=True, controls=baseline),
    ):
        missing = review(edge)
        print(f"{edge.source} -> {edge.destination}: {', '.join(missing) or 'ready for review'}")
