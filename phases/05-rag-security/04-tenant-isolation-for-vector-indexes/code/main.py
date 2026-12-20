"""Compare unsafe global vector-style search with tenant-scoped retrieval."""
from dataclasses import dataclass
import re

TOKEN_RE = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class Document:
    tenant_id: str
    doc_id: str
    allowed_groups: frozenset
    text: str


@dataclass(frozen=True)
class Principal:
    tenant_id: str
    groups: frozenset


class TenantIndex:
    def __init__(self):
        self._namespaces = {}

    def add(self, document):
        if not isinstance(document, Document):
            raise ValueError("index accepts Document records only")
        if not document.tenant_id.strip() or not document.doc_id.strip() or not document.text.strip():
            raise ValueError("document tenant, id, and text must be non-empty")
        namespace = self._namespaces.setdefault(document.tenant_id, [])
        if any(existing.doc_id == document.doc_id for existing in namespace):
            raise ValueError("document id must be unique within its tenant")
        namespace.append(document)

    def search(self, principal, query, k=3):
        if not isinstance(principal, Principal) or not principal.tenant_id.strip():
            raise ValueError("a trusted authenticated principal is required")
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query must be non-empty text")
        if isinstance(k, bool) or not isinstance(k, int) or k < 1:
            raise ValueError("k must be a positive integer")
        query_words = set(TOKEN_RE.findall(query.lower()))
        candidates = []
        for document in self._namespaces.get(principal.tenant_id, ()):
            # Re-check metadata so corrupt or misplaced records fail closed.
            if document.tenant_id != principal.tenant_id:
                continue
            if not (document.allowed_groups & principal.groups):
                continue
            score = len(query_words & set(TOKEN_RE.findall(document.text.lower())))
            if score:
                candidates.append((score, document.doc_id, document))
        return tuple(row[2] for row in sorted(candidates, key=lambda row: (-row[0], row[1]))[:k])

    def unsafe_global_search(self, query, k=3):
        """Teaching-only anti-pattern: intentionally ignores tenant and ACL."""
        query_words = set(TOKEN_RE.findall(query.lower()))
        scored = []
        for namespace in self._namespaces.values():
            for document in namespace:
                score = len(query_words & set(TOKEN_RE.findall(document.text.lower())))
                if score:
                    scored.append((score, document.tenant_id, document.doc_id, document))
        return tuple(row[3] for row in sorted(scored, key=lambda row: (-row[0], row[1], row[2]))[:k])


def build_demo_index():
    index = TenantIndex()
    index.add(Document("tenant-a", "payroll", frozenset({"finance"}), "Finance salary and payroll report for tenant A."))
    index.add(Document("tenant-a", "faq", frozenset({"support"}), "Password reset support instructions for tenant A."))
    index.add(Document("tenant-b", "payroll", frozenset({"finance"}), "Finance salary and payroll report for tenant B."))
    return index


def main():
    index = build_demo_index()
    principal = Principal("tenant-a", frozenset({"finance"}))
    query = "finance payroll salary"
    unsafe = index.unsafe_global_search(query)
    safe = index.search(principal, query)
    print(f"Unsafe global search tenants: {', '.join(doc.tenant_id for doc in unsafe)}")
    print(f"Scoped search tenants: {', '.join(doc.tenant_id for doc in safe)}")
    print(f"Scoped result count: {len(safe)}")
    print("Identity must come from the authenticated server context, not the prompt.")


if __name__ == "__main__":
    main()
