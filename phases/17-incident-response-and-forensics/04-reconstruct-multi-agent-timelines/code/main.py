"""Build causal layers from verified parent links in one incident trace."""

from graphlib import TopologicalSorter
from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    event_id: str
    agent: str
    clock: int
    parents: tuple[str, ...] = ()


def layers(events: list[Event]) -> list[tuple[str, ...]]:
    ids = {event.event_id for event in events}
    if len(ids) != len(events):
        raise ValueError("duplicate event ID")
    if any(set(event.parents) - ids for event in events):
        raise ValueError("missing parent evidence")
    graph = TopologicalSorter({event.event_id: event.parents for event in events})
    graph.prepare()
    result = []
    while graph.is_active():
        ready = tuple(sorted(graph.get_ready()))
        result.append(ready)
        graph.done(*ready)
    return result


if __name__ == "__main__":
    trace = [Event("gateway", "orchestrator", 105),
             Event("retrieval", "reader", 102, ("gateway",)),
             Event("policy", "checker", 108, ("gateway",)),
             Event("reply", "orchestrator", 110, ("retrieval", "policy"))]
    for index, layer in enumerate(layers(trace), 1):
        print(f"layer {index}: {', '.join(layer)}")
