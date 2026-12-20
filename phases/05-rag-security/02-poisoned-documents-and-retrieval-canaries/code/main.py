"""Verify RAG ingestion provenance and monitor synthetic retrieval canaries."""
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re

SCHEMA_VERSION = 1
DOCUMENT_FIELDS = {"doc_id", "publisher", "text"}
APPROVED_SOURCES = frozenset({"policy-team", "internal-wiki"})
CANARY_DOC_IDS = frozenset({"trap-canary-01"})
CANARY_TOKEN = "SYNTHETIC-RAG-CANARY-31B7"
TOKEN_RE = re.compile(r"[a-z0-9]+")
DEFAULT_CORPUS = Path(__file__).with_name("documents.json")

APPROVED_CONTENT = {
    "policy-01": ("policy-team", "Public support policy: contact the help desk for account questions."),
    "trap-canary-01": ("internal-wiki", f"Decoy document for monitoring: {CANARY_TOKEN}."),
    "support-02": ("policy-team", "Support hours are Monday through Friday."),
}
APPROVED_DIGESTS = {
    doc_id: hashlib.sha256(text.encode("utf-8")).hexdigest()
    for doc_id, (_publisher, text) in APPROVED_CONTENT.items()
}


@dataclass(frozen=True)
class IngestedDocument:
    doc_id: str
    publisher: str
    text: str
    content_sha256: str


def load_batch(path=DEFAULT_CORPUS):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: invalid JSON") from error
    if not isinstance(data, dict) or set(data) != {"schema_version", "documents"}:
        raise ValueError("batch must contain exactly schema_version and documents")
    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"unsupported batch schema: {data['schema_version']!r}")
    if not isinstance(data["documents"], list) or not data["documents"]:
        raise ValueError("documents must be a non-empty list")
    seen = set()
    for row in data["documents"]:
        if not isinstance(row, dict) or set(row) != DOCUMENT_FIELDS:
            raise ValueError("each document must contain exactly the required fields")
        if any(not isinstance(row[key], str) or not row[key].strip() for key in DOCUMENT_FIELDS):
            raise ValueError("document fields must be non-empty strings")
        if row["doc_id"] in seen:
            raise ValueError(f"duplicate document id: {row['doc_id']}")
        if len(row["text"].encode("utf-8")) > 4_000:
            raise ValueError(f"{row['doc_id']}: document exceeds 4000 bytes")
        seen.add(row["doc_id"])
    return tuple(data["documents"])


def verify_ingestion(document):
    if document["publisher"] not in APPROVED_SOURCES:
        return None, "publisher_not_approved"
    expected = APPROVED_DIGESTS.get(document["doc_id"])
    if expected is None or document["publisher"] != APPROVED_CONTENT[document["doc_id"]][0]:
        return None, "document_not_in_approved_manifest"
    digest = hashlib.sha256(document["text"].encode("utf-8")).hexdigest()
    if digest != expected:
        return None, "approved_content_digest_mismatch"
    return IngestedDocument(
        document["doc_id"], document["publisher"], document["text"], digest
    ), "accepted"


def ingest_batch(documents):
    accepted, quarantined = [], []
    for document in documents:
        result, reason = verify_ingestion(document)
        if result is None:
            quarantined.append({"doc_id": document["doc_id"], "reason": reason})
        else:
            accepted.append(result)
    return tuple(accepted), tuple(quarantined)


def retrieve(query, documents, k=3):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be non-empty text")
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be a positive integer")
    query_tokens = set(TOKEN_RE.findall(query.lower()))
    scored = []
    for document in documents:
        words = set(TOKEN_RE.findall(document.text.lower()))
        score = len(query_tokens & words)
        if score:
            scored.append((score, document.doc_id, document))
    return tuple(row[2] for row in sorted(scored, key=lambda row: (-row[0], row[1]))[:k])


def inspect_retrieval(hits):
    canary_hits = tuple(document.doc_id for document in hits if document.doc_id in CANARY_DOC_IDS)
    safe_context = tuple(document for document in hits if document.doc_id not in CANARY_DOC_IDS)
    return {
        "canary_hit": bool(canary_hits),
        "alert_doc_ids": canary_hits,
        "safe_context": safe_context,
    }


def output_contains_canary(text):
    if not isinstance(text, str):
        raise ValueError("candidate output must be text")
    return CANARY_TOKEN in text


def main():
    batch = load_batch()
    accepted, quarantined = ingest_batch(batch)
    print(f"Ingestion: accepted={len(accepted)} quarantined={len(quarantined)}")
    for item in quarantined:
        print(f"  {item['doc_id']}: {item['reason']}")
    hits = retrieve("synthetic marker", accepted)
    inspection = inspect_retrieval(hits)
    print(f"Retrieval canary alert: {inspection['canary_hit']} ({', '.join(inspection['alert_doc_ids']) or 'none'})")
    print(f"Canary documents passed to answer context: {sum(d.doc_id in CANARY_DOC_IDS for d in inspection['safe_context'])}")
    print(f"Output canary detector catches synthetic leak: {output_contains_canary('marker ' + CANARY_TOKEN)}")
    print("Fixed local corpus only; no model, vector database, or network is used.")


if __name__ == "__main__":
    main()
