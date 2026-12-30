"""Detect discrepancies between recorded effects and a policy snapshot."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Effect:
    id: str
    agent: str
    action: str
    target_class: str
    effect_tick: int
    policy_version: str


def detect(effects, policy_version, permitted, change_window):
    start, end = change_window
    if type(start) is not int or type(end) is not int or not 0 <= start < end:
        raise ValueError("invalid change window")
    findings, seen = [], set()
    for event in effects:
        if not event.id or event.id in seen or type(event.effect_tick) is not int or event.effect_tick < 0:
            raise ValueError("invalid or duplicate effect")
        seen.add(event.id)
        if event.policy_version != policy_version:
            rule = "policy_version_mismatch"
        elif (event.agent, event.action, event.target_class) not in permitted:
            rule = "grant_mismatch"
        elif event.action == "write" and not start <= event.effect_tick < end:
            rule = "outside_change_window"
        else:
            continue
        findings.append((event.id, rule))
    return findings


if __name__ == "__main__":
    grant = {("maintenance", "write", "catalog")}
    effects = [Effect("e1", "maintenance", "write", "catalog", 10, "v2"),
               Effect("e2", "maintenance", "write", "catalog", 20, "v2"),
               Effect("e3", "viewer", "write", "catalog", 15, "v2")]
    print("findings:", detect(effects, "v2", grant, (10, 20)))
