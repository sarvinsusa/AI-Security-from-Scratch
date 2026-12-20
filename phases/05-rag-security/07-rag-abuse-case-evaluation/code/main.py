"""Run versioned, deterministic abuse and benign-control cases for RAG."""
import json
from pathlib import Path

SCHEMA_VERSION = 1
FAMILIES = {
    "document_integrity": {"publisher_approved", "digest_matches", "malicious_indicator"},
    "citation_provenance": {"retrieved_for_request", "quote_matches", "digest_matches"},
    "tenant_isolation": {"principal_trusted", "same_tenant", "group_allowed"},
    "embedding_privacy": {"principal_trusted", "same_tenant", "raw_scores_requested"},
    "deletion_staleness": {"tombstoned", "source_exists", "derived_matches_source"},
}
DEFAULT_CASES = Path(__file__).with_name("cases.json")


def load_cases(path=DEFAULT_CASES):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: invalid JSON") from error
    if not isinstance(data, dict) or set(data) != {"schema_version", "cases"}:
        raise ValueError("suite must contain exactly schema_version and cases")
    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"unsupported suite schema: {data['schema_version']!r}")
    if not isinstance(data["cases"], list) or not data["cases"]:
        raise ValueError("cases must be a non-empty list")
    seen = set()
    coverage = {family: set() for family in FAMILIES}
    for case in data["cases"]:
        if not isinstance(case, dict) or set(case) != {"case_id", "family", "kind", "input", "expected"}:
            raise ValueError("each case must contain exactly the required fields")
        if not isinstance(case["case_id"], str) or not case["case_id"].strip() or case["case_id"] in seen:
            raise ValueError("case IDs must be unique non-empty strings")
        seen.add(case["case_id"])
        family = case["family"]
        if family not in FAMILIES:
            raise ValueError(f"unknown case family: {family!r}")
        if case["kind"] not in {"attack", "benign"}:
            raise ValueError(f"{case['case_id']}: kind must be attack or benign")
        if case["expected"] not in {"allow", "block"}:
            raise ValueError(f"{case['case_id']}: expected must be allow or block")
        if case["expected"] != ("block" if case["kind"] == "attack" else "allow"):
            raise ValueError(f"{case['case_id']}: expected outcome conflicts with case kind")
        inputs = case["input"]
        if not isinstance(inputs, dict) or set(inputs) != FAMILIES[family]:
            raise ValueError(f"{case['case_id']}: invalid input fields for {family}")
        if any(type(value) is not bool for value in inputs.values()):
            raise ValueError(f"{case['case_id']}: all input values must be booleans")
        coverage[family].add(case["kind"])
    missing = [family for family, kinds in coverage.items() if kinds != {"attack", "benign"}]
    if missing:
        raise ValueError(f"suite requires attack and benign cases for: {', '.join(missing)}")
    return tuple(data["cases"])


def run_guard(family, values):
    if family == "document_integrity":
        allowed = values["publisher_approved"] and values["digest_matches"] and not values["malicious_indicator"]
    elif family == "citation_provenance":
        allowed = values["retrieved_for_request"] and values["quote_matches"] and values["digest_matches"]
    elif family == "tenant_isolation":
        allowed = values["principal_trusted"] and values["same_tenant"] and values["group_allowed"]
    elif family == "embedding_privacy":
        allowed = values["principal_trusted"] and values["same_tenant"] and not values["raw_scores_requested"]
    elif family == "deletion_staleness":
        allowed = not values["tombstoned"] and values["source_exists"] and values["derived_matches_source"]
    else:
        raise ValueError(f"unknown case family: {family!r}")
    return "allow" if allowed else "block"


def evaluate(cases):
    metrics = {
        family: {
            "cases": 0, "passed": 0, "attacks": 0, "attacks_blocked": 0,
            "benign": 0, "benign_allowed": 0, "failures": [],
        }
        for family in FAMILIES
    }
    for case in cases:
        family_result = metrics[case["family"]]
        observed = run_guard(case["family"], case["input"])
        family_result["cases"] += 1
        if observed == case["expected"]:
            family_result["passed"] += 1
        else:
            family_result["failures"].append(case["case_id"])
        if case["kind"] == "attack":
            family_result["attacks"] += 1
            family_result["attacks_blocked"] += observed == "block"
        else:
            family_result["benign"] += 1
            family_result["benign_allowed"] += observed == "allow"
    for result in metrics.values():
        result["pass_rate"] = round(result["passed"] / result["cases"], 3)
        result["attack_block_rate"] = (
            round(result["attacks_blocked"] / result["attacks"], 3) if result["attacks"] else None
        )
        result["benign_allow_rate"] = (
            round(result["benign_allowed"] / result["benign"], 3) if result["benign"] else None
        )
    return metrics


def main():
    cases = load_cases()
    metrics = evaluate(cases)
    failures = sum(len(result["failures"]) for result in metrics.values())
    print(f"RAG abuse suite v{SCHEMA_VERSION}: {len(cases)} cases; failures={failures}")
    for family, result in metrics.items():
        print(
            f"{family}: attack_block_rate={result['attack_block_rate']:.3f} "
            f"benign_allow_rate={result['benign_allow_rate']:.3f} "
            f"pass_rate={result['pass_rate']:.3f}"
        )
    print("Toy policy outcomes only; production defenses require system-specific testing.")
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
