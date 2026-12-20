"""Explore representation-aware text screening and constrained tabular evasion."""
import math
import re
import unicodedata

TOKEN_RE = re.compile(r"[a-z0-9]+")
SENSITIVE_TOKENS = frozenset({"fraud", "qzxmarker"})


def canonical_text(text):
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    return unicodedata.normalize("NFKC", text).casefold()


def raw_text_flag(text):
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    return bool(SENSITIVE_TOKENS & set(TOKEN_RE.findall(text.casefold())))


def normalized_text_flag(text):
    return bool(SENSITIVE_TOKENS & set(TOKEN_RE.findall(canonical_text(text))))


def validate_tabular(row):
    if not isinstance(row, dict) or set(row) != {"amount", "balance", "frequency"}:
        raise ValueError("tabular record fields must match the schema")
    for field, value in row.items():
        if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
            raise ValueError(f"{field} must be finite and between zero and one")
    if row["amount"] > row["balance"]:
        raise ValueError("amount cannot exceed available balance")
    return row


def tabular_score(row):
    validate_tabular(row)
    return 0.7 * row["amount"] + 0.3 * row["frequency"]


def tabular_flag(row, threshold=0.6):
    if not math.isfinite(threshold) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be between zero and one")
    return tabular_score(row) >= threshold


def lower_risk_feature(row, new_amount):
    """Simulate a feasible value change; authenticity is a separate control."""
    changed = {**row, "amount": new_amount}
    validate_tabular(changed)
    return changed


def main():
    encoded = "ＦＲＡＵＤ request"
    original = {"amount": 0.8, "balance": 1.0, "frequency": 0.8}
    evaded = lower_risk_feature(original, 0.4)
    print(f"raw text detector sees full-width token: {raw_text_flag(encoded)}")
    print(f"normalized text detector sees full-width token: {normalized_text_flag(encoded)}")
    print(f"ordinary text control flagged: {normalized_text_flag('ordinary support request')}")
    print(f"tabular score before/after feasible change: {tabular_score(original):.2f}/{tabular_score(evaded):.2f}")
    print(f"tabular decision before/after: {tabular_flag(original)}/{tabular_flag(evaded)}")
    print("Normalization and range checks help; trusted feature sourcing is still required.")


if __name__ == "__main__":
    main()
