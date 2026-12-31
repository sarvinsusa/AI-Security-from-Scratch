"""Decide whether a proposed containment action is ready; perform no effects."""

from dataclasses import dataclass


@dataclass(frozen=True)
class State:
    boundary_isolated: bool
    verified_capture: str | None = None


def review(state: State, action: str, target: str) -> str:
    if not target:
        raise ValueError("containment target required")
    if action == "isolate":
        return "isolate-now"
    if action != "retire":
        raise ValueError("unknown containment action")
    if not state.boundary_isolated:
        return "isolate-first"
    if state.verified_capture != target:
        return "preserve-first"
    return "ready-for-approval"


if __name__ == "__main__":
    for action, state in (("isolate", State(False)), ("retire", State(False)),
                          ("retire", State(True)), ("retire", State(True, "worker-7"))):
        print(f"{action}: {review(state, action, 'worker-7')}")
