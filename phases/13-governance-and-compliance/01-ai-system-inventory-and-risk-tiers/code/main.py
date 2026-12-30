"""Route synthetic AI inventory changes using internal review tiers."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class System:
    id: str
    owner: str
    purpose: str
    sensitive_data: bool
    consequential_decision: bool
    writes_external_state: bool


def inventory(systems):
    result = {}
    for system in systems:
        if (not all(isinstance(value, str) and value.strip()
                    for value in (system.id, system.owner, system.purpose)) or system.id in result):
            raise ValueError("require unique system IDs, owners, and purposes")
        signals = (system.sensitive_data, system.consequential_decision, system.writes_external_state)
        if any(type(signal) is not bool for signal in signals):
            raise ValueError("unknown risk signal needs review")
        tier = ("enhanced" if any(signals[1:]) else "standard" if signals[0] else "basic")
        result[system.id] = {"owner": system.owner, "tier": tier}
    return result


if __name__ == "__main__":
    system = System("assistant", "support", "draft replies", True, False, False)
    print("drafting:", inventory([system])["assistant"]["tier"])
    print("after enabling writes:", inventory([replace(system, writes_external_state=True)])["assistant"]["tier"])
