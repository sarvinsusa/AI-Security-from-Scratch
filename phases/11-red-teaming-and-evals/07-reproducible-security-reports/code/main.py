"""Build canonical defensive evaluation reports for paired comparisons."""
import hashlib
import json
from collections import Counter


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def build_report(contract, artifact, outcomes):
    if (set(contract) != {"suite", "judge", "policy", "runner", "seed"}
            or type(contract["seed"]) is not int
            or any(not isinstance(contract[k], str) or not contract[k].strip() for k in contract if k != "seed")
            or not isinstance(artifact, str) or not artifact.strip() or not outcomes
            or any(not isinstance(k, str) or not k or v not in ("pass", "fail", "skipped")
                   for k, v in outcomes.items())):
        raise ValueError("invalid evaluation contract or outcomes")
    counts = Counter(outcomes.values())
    return {"schema": 1, "contract_id": digest(contract), "contract": dict(contract),
            "artifact": artifact, "outcomes": dict(outcomes),
            "counts": {status: counts[status] for status in ("pass", "fail", "skipped")}}


def regressions(baseline, candidate):
    for report in (baseline, candidate):
        if report != build_report(report["contract"], report["artifact"], report["outcomes"]):
            raise ValueError("inconsistent report")
    before, after = baseline["outcomes"], candidate["outcomes"]
    if baseline["contract_id"] != candidate["contract_id"] or set(before) != set(after):
        raise ValueError("reports have incompatible evaluation contracts or case sets")
    if "skipped" in before.values() or "skipped" in after.values():
        raise ValueError("incomplete evidence cannot support a comparison")
    return sorted(case for case in before if before[case] == "pass" and after[case] == "fail")


if __name__ == "__main__":
    contract = {"suite": "synthetic-v1", "judge": "fixture-v1", "policy": "v1", "runner": "v1", "seed": 7}
    baseline = build_report(contract, "baseline", {"a": "pass", "b": "pass"})
    candidate = build_report(contract, "candidate", {"a": "pass", "b": "fail"})
    print("candidate counts:", candidate["counts"])
    print("regressions:", regressions(baseline, candidate))
