"""Review a locally defined evidence profile organized by AI RMF functions."""
from dataclasses import dataclass


PROFILE = {
    "GOVERN": "owner-and-policy",
    "MAP": "context-and-harms",
    "MEASURE": "evaluation",
    "MANAGE": "treatment-and-rollback",
}


@dataclass(frozen=True)
class Evidence:
    kind: str
    release: str
    approved: bool


def gaps(release, records):
    if not release or any(type(record.approved) is not bool for record in records.values()):
        raise ValueError("require a release and explicit approval decisions")
    missing = []
    for function, kind in PROFILE.items():
        record = records.get(function)
        if record is None:
            missing.append((function, "missing"))
        elif (record.kind, record.release) != (kind, release):
            missing.append((function, "wrong kind or release"))
        elif not record.approved:
            missing.append((function, "not approved"))
    return missing


if __name__ == "__main__":
    records = {function: Evidence(kind, "r1", True) for function, kind in PROFILE.items()}
    print("r1 gaps:", gaps("r1", records))
    records["MEASURE"] = Evidence("evaluation", "r0", True)
    print("after substituting older evaluation:", gaps("r1", records))
