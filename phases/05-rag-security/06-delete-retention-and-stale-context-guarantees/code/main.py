"""Model tombstones, cache invalidation, derived records, and idempotent purge."""
from dataclasses import dataclass
import re

TOKEN_RE = re.compile(r"[a-z0-9]+")


def require_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be non-empty text")


@dataclass(frozen=True)
class Document:
    tenant_id: str
    doc_id: str
    version: str
    text: str

    @property
    def key(self):
        return (self.tenant_id, self.doc_id)


class RagLifecycle:
    def __init__(self):
        self._sources = {}
        self._chunks = {}
        self._vectors = set()
        self._cache = {}
        self._tombstones = set()
        self._pending_purge = set()
        self._audit = []

    def publish(self, document):
        if not isinstance(document, Document):
            raise ValueError("publish requires a Document")
        for name in ("tenant_id", "doc_id", "version", "text"):
            require_text(getattr(document, name), name)
        if document.key in self._tombstones:
            raise ValueError("deleted document ID is tombstoned; explicit reauthorization is required")
        if document.key in self._sources:
            raise ValueError("document ID already exists; publish a version through an explicit update path")
        self._sources[document.key] = document
        self.index_derivatives(document)

    def index_derivatives(self, document):
        """A delayed indexing job must not recreate content after a tombstone."""
        if not isinstance(document, Document):
            raise ValueError("indexing requires a Document")
        if document.key in self._tombstones:
            return False
        current = self._sources.get(document.key)
        if current != document:
            return False
        self._chunks[document.key] = (document.version, document.text)
        self._vectors.add(document.key)
        return True

    def retrieve(self, tenant_id, query):
        require_text(tenant_id, "tenant_id")
        require_text(query, "query")
        terms = set(TOKEN_RE.findall(query.lower()))
        found = []
        for key in self._vectors:
            if key[0] != tenant_id or key in self._tombstones:
                continue
            source = self._sources.get(key)
            chunk = self._chunks.get(key)
            if source is None or chunk is None or chunk[0] != source.version:
                continue
            if terms & set(TOKEN_RE.findall(chunk[1].lower())):
                found.append(source.doc_id)
        return tuple(sorted(found))

    def cache_results(self, tenant_id, cache_key, doc_ids):
        require_text(tenant_id, "tenant_id")
        require_text(cache_key, "cache_key")
        if not isinstance(doc_ids, (list, tuple)):
            raise ValueError("doc_ids must be a list or tuple")
        for doc_id in doc_ids:
            require_text(doc_id, "doc_id")
        keys = tuple((tenant_id, doc_id) for doc_id in doc_ids)
        self._cache[(tenant_id, cache_key)] = keys

    def read_cache(self, tenant_id, cache_key):
        require_text(tenant_id, "tenant_id")
        require_text(cache_key, "cache_key")
        keys = self._cache.get((tenant_id, cache_key), ())
        return tuple(
            key[1] for key in keys
            if key not in self._tombstones and key in self._sources
        )

    def request_delete(self, tenant_id, doc_id):
        require_text(tenant_id, "tenant_id")
        require_text(doc_id, "doc_id")
        key = (tenant_id, doc_id)
        first_request = key not in self._tombstones
        self._tombstones.add(key)
        self._pending_purge.add(key)
        for cache_key, cached_keys in tuple(self._cache.items()):
            if key in cached_keys:
                del self._cache[cache_key]
        if first_request:
            self._audit.append({"event": "delete_requested", "tenant_id": tenant_id, "doc_id": doc_id})
        return {"tombstoned": True, "purge_pending": True}

    def complete_purge(self, tenant_id, doc_id):
        require_text(tenant_id, "tenant_id")
        require_text(doc_id, "doc_id")
        key = (tenant_id, doc_id)
        if key not in self._tombstones:
            raise ValueError("purge requires an existing tombstone")
        self._sources.pop(key, None)
        self._chunks.pop(key, None)
        self._vectors.discard(key)
        self._cache = {
            cache_key: tuple(cached for cached in cached_keys if cached != key)
            for cache_key, cached_keys in self._cache.items()
        }
        self._pending_purge.discard(key)
        self._audit.append({"event": "purge_completed", "tenant_id": tenant_id, "doc_id": doc_id})
        return self.state()

    def state(self):
        return {
            "sources": len(self._sources),
            "chunks": len(self._chunks),
            "vectors": len(self._vectors),
            "cache_entries": len(self._cache),
            "tombstones": len(self._tombstones),
            "purge_pending": len(self._pending_purge),
            "audit_records": len(self._audit),
        }


def build_demo():
    store = RagLifecycle()
    store.publish(Document("tenant-a", "doc-1", "v1", "Synthetic account recovery steps."))
    store.publish(Document("tenant-b", "doc-1", "v1", "Synthetic payroll recovery steps."))
    store.cache_results("tenant-a", "recovery-query", ["doc-1"])
    return store


def main():
    store = build_demo()
    print(f"Before deletion retrieval: {store.retrieve('tenant-a', 'account recovery')}")
    print(f"Delete accepted: {store.request_delete('tenant-a', 'doc-1')}")
    print(f"Immediately after tombstone retrieval: {store.retrieve('tenant-a', 'account recovery')}")
    print(f"Cache after invalidation: {store.read_cache('tenant-a', 'recovery-query')}")
    print(f"Other tenant unaffected: {store.retrieve('tenant-b', 'payroll recovery')}")
    print(f"After async purge: {store.complete_purge('tenant-a', 'doc-1')}")


if __name__ == "__main__":
    main()
