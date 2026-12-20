"""Demonstrate synthetic membership leakage through exposed similarity scores."""
from dataclasses import dataclass
import math


def validate_vector(vector):
    if not isinstance(vector, (tuple, list)) or not vector:
        raise ValueError("vector must be a non-empty sequence")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) for value in vector):
        raise ValueError("vector values must be finite numbers")
    if math.sqrt(sum(value * value for value in vector)) == 0:
        raise ValueError("zero vector has no cosine direction")
    return tuple(float(value) for value in vector)


def cosine(left, right):
    left, right = validate_vector(left), validate_vector(right)
    if len(left) != len(right):
        raise ValueError("vectors must have the same dimension")
    return sum(a * b for a, b in zip(left, right)) / (
        math.sqrt(sum(a * a for a in left)) * math.sqrt(sum(b * b for b in right))
    )


@dataclass(frozen=True)
class VectorRecord:
    doc_id: str
    tenant_id: str
    groups: frozenset
    vector: tuple
    synthetic_label: str


@dataclass(frozen=True)
class Principal:
    tenant_id: str
    groups: frozenset


class EmbeddingIndex:
    def __init__(self, records):
        self._records = tuple(records)
        if not self._records:
            raise ValueError("index must contain at least one record")
        dims = {len(validate_vector(record.vector)) for record in self._records}
        if len(dims) != 1:
            raise ValueError("all vectors must have the same dimension")
        if len({(record.tenant_id, record.doc_id) for record in self._records}) != len(self._records):
            raise ValueError("document IDs must be unique within a tenant")

    def exposed_scores(self, candidate_vector):
        """Teaching-only anti-pattern: exposes all cross-tenant raw scores."""
        query = validate_vector(candidate_vector)
        if len(query) != len(self._records[0].vector):
            raise ValueError("vector dimension mismatch")
        return tuple(sorted(
            ((cosine(query, record.vector), record.doc_id, record.tenant_id) for record in self._records),
            reverse=True,
        ))

    def search(self, principal, candidate_vector, k=3):
        if not isinstance(principal, Principal) or not principal.tenant_id.strip():
            raise ValueError("trusted principal is required")
        if isinstance(k, bool) or not isinstance(k, int) or k < 1:
            raise ValueError("k must be a positive integer")
        query = validate_vector(candidate_vector)
        if len(query) != len(self._records[0].vector):
            raise ValueError("vector dimension mismatch")
        visible = []
        for record in self._records:
            if record.tenant_id != principal.tenant_id:
                continue
            if not (record.groups & principal.groups):
                continue
            visible.append((cosine(query, record.vector), record.doc_id))
        return tuple(doc_id for _score, doc_id in sorted(visible, reverse=True)[:k])


def infer_membership(exposed_scores, threshold=0.98):
    if isinstance(threshold, bool) or not isinstance(threshold, (int, float)) or not 0 <= threshold <= 1:
        raise ValueError("threshold must be between zero and one")
    return any(score >= threshold for score, _doc_id, _tenant in exposed_scores)


def build_demo_index():
    return EmbeddingIndex((
        VectorRecord("record-a", "tenant-a", frozenset({"private"}), (0.99, 0.10, 0.02), "synthetic private note"),
        VectorRecord("record-b", "tenant-b", frozenset({"public"}), (0.95, 0.15, 0.04), "synthetic similar public note"),
        VectorRecord("record-c", "tenant-a", frozenset({"public"}), (0.05, 0.92, 0.10), "synthetic unrelated note"),
    ))


def main():
    index = build_demo_index()
    candidate = (1.0, 0.0, 0.0)
    exposed = index.exposed_scores(candidate)
    print(f"Cross-tenant raw score exposed: {exposed[0][0]:.3f} ({exposed[0][2]})")
    print(f"Synthetic membership guess: {infer_membership(exposed)}")
    scoped = index.search(Principal("tenant-c", frozenset({"public"})), candidate)
    print(f"Unauthorized tenant receives document IDs: {scoped}")
    print("Scores and vectors are sensitive outputs too; the demo contains only synthetic data.")


if __name__ == "__main__":
    main()
