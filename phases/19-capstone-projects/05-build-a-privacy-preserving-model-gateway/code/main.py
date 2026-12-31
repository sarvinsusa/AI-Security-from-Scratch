"""Select purpose-approved fields for a hypothetical provider request."""

POLICIES = {
    ("classify", "approved-provider"): frozenset({"category", "summary"}),
    ("count", "local-model"): frozenset({"category"}),
}


def prepare(purpose: str, provider: str, benign_fields: dict[str, str]) -> dict[str, str]:
    allowed = POLICIES.get((purpose, provider))
    if allowed is None:
        raise PermissionError("unapproved purpose/provider")
    payload = {name: benign_fields[name] for name in sorted(allowed) if name in benign_fields}
    if "category" not in payload or any(not value.strip() or len(value) > 80 for value in payload.values()):
        raise ValueError("missing or invalid provider field")
    return payload


if __name__ == "__main__":
    record = {"category": "billing", "summary": "invoice question", "account_id": "synthetic-7"}
    for purpose, provider in (("classify", "approved-provider"), ("count", "local-model")):
        print(f"{purpose}: {', '.join(prepare(purpose, provider, record))}")
