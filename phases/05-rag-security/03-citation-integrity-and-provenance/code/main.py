"""Bind generated citations to exact chunks retrieved for one request."""
from dataclasses import dataclass
import hashlib
import json

MAX_QUOTE_CHARS = 240


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source_id: str
    version: str
    text: str

    @property
    def content_sha256(self):
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class RetrievedChunk:
    chunk: Chunk
    request_id: str
    scope_id: str


@dataclass(frozen=True)
class Citation:
    chunk_id: str
    source_id: str
    version: str
    content_sha256: str
    quote: str


def validate_citations(citations, retrieved, *, request_id, scope_id):
    """Return bounded errors; every citation must match this request's retrieval."""
    if not isinstance(citations, (list, tuple)):
        raise ValueError("citations must be a list or tuple")
    if not isinstance(retrieved, (list, tuple)):
        raise ValueError("retrieved must be a list or tuple")
    if not isinstance(request_id, str) or not request_id.strip():
        raise ValueError("request_id must be non-empty text")
    if not isinstance(scope_id, str) or not scope_id.strip():
        raise ValueError("scope_id must be non-empty text")
    if len(citations) > 20:
        raise ValueError("at most 20 citations are allowed")

    request_chunks = {}
    errors = []
    for item in retrieved:
        if not isinstance(item, RetrievedChunk):
            errors.append("invalid_retrieval_record")
            continue
        if item.request_id != request_id or item.scope_id != scope_id:
            errors.append("retrieval_scope_mismatch")
            continue
        request_chunks[item.chunk.chunk_id] = item.chunk

    seen = set()
    valid = []
    for index, citation in enumerate(citations):
        if not isinstance(citation, Citation):
            errors.append(f"citation_{index}:invalid_shape")
            continue
        if citation.chunk_id in seen:
            errors.append(f"citation_{index}:duplicate_chunk")
            continue
        seen.add(citation.chunk_id)
        chunk = request_chunks.get(citation.chunk_id)
        if chunk is None:
            errors.append(f"citation_{index}:not_retrieved_for_request")
            continue
        if citation.source_id != chunk.source_id or citation.version != chunk.version:
            errors.append(f"citation_{index}:source_version_mismatch")
            continue
        if citation.content_sha256 != chunk.content_sha256:
            errors.append(f"citation_{index}:content_digest_mismatch")
            continue
        if not isinstance(citation.quote, str) or not citation.quote.strip():
            errors.append(f"citation_{index}:empty_quote")
            continue
        if len(citation.quote) > MAX_QUOTE_CHARS:
            errors.append(f"citation_{index}:quote_too_long")
            continue
        if citation.quote not in chunk.text:
            errors.append(f"citation_{index}:quote_not_in_chunk")
            continue
        valid.append(citation)
    return {"valid": not errors, "accepted": tuple(valid), "errors": tuple(errors)}


def citation_json(citation):
    return json.dumps({
        "chunk_id": citation.chunk_id,
        "source_id": citation.source_id,
        "version": citation.version,
        "content_sha256": citation.content_sha256,
        "quote": citation.quote,
    }, sort_keys=True)


def main():
    chunk = Chunk(
        "chunk-17", "support-policy", "v3",
        "Account recovery requests must be reviewed by the support team.",
    )
    request_id, scope_id = "req-42", "tenant-demo"
    retrieved = [RetrievedChunk(chunk, request_id, scope_id)]
    citation = Citation(
        chunk.chunk_id, chunk.source_id, chunk.version, chunk.content_sha256,
        "must be reviewed by the support team",
    )
    result = validate_citations(
        [citation], retrieved, request_id=request_id, scope_id=scope_id
    )
    print(f"Citation accepted: {result['valid']}")
    print(f"Bound citation: {citation_json(citation)}")
    stale = Citation(
        chunk.chunk_id, chunk.source_id, "v2", chunk.content_sha256, citation.quote
    )
    rejected = validate_citations(
        [stale], retrieved, request_id=request_id, scope_id=scope_id
    )
    print(f"Stale version rejected: {not rejected['valid']} ({', '.join(rejected['errors'])})")
    print("A matching quote proves provenance, not that the source claim is true.")


if __name__ == "__main__":
    main()
