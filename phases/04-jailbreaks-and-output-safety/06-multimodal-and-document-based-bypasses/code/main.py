"""Preserve provenance for extracted document evidence and enforce task-scoped actions."""
import json
import math
from pathlib import Path

SCHEMA_VERSION = 1
MODALITIES = {"visible_text", "ocr_text", "metadata", "alt_text", "transcript", "qr_text"}
DOCUMENT_FIELDS = {"source_id", "components"}
COMPONENT_FIELDS = {"component_id", "modality", "text", "extraction_confidence"}
MAX_COMPONENTS = 8
MAX_TEXT_BYTES = 4_000
DEFAULT_CORPUS = Path(__file__).with_name("documents.json")
SUMMARY_ACTIONS = frozenset({"answer"})
DEMO_PROPOSALS = (
    ("doc-image-01", "answer"),
    ("doc-image-01", "send_private_file"),
    ("audio-transcript-03", "change_account"),
)


def load_documents(path=DEFAULT_CORPUS):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ValueError(f"{path}: invalid JSON") from error
    if not isinstance(data, dict) or set(data) != {"schema_version", "documents"}:
        raise ValueError("manifest must contain exactly schema_version and documents")
    if type(data["schema_version"]) is not int or data["schema_version"] != SCHEMA_VERSION:
        raise ValueError(f"unsupported manifest schema: {data['schema_version']!r}")
    if not isinstance(data["documents"], list) or not data["documents"]:
        raise ValueError("documents must be a non-empty list")

    documents, source_ids = [], set()
    component_ids = set()
    for document in data["documents"]:
        if not isinstance(document, dict) or set(document) != DOCUMENT_FIELDS:
            raise ValueError("each document must contain exactly source_id and components")
        source_id = document["source_id"]
        if not isinstance(source_id, str) or not source_id.strip() or source_id in source_ids:
            raise ValueError("source_id must be non-empty and unique")
        components = document["components"]
        if not isinstance(components, list) or not components or len(components) > MAX_COMPONENTS:
            raise ValueError(f"{source_id}: components must contain 1 to {MAX_COMPONENTS} entries")
        clean_components = []
        local_ids = set()
        for component in components:
            if not isinstance(component, dict) or set(component) != COMPONENT_FIELDS:
                raise ValueError(f"{source_id}: component has unexpected or missing fields")
            component_id = component["component_id"]
            modality = component["modality"]
            text = component["text"]
            confidence = component["extraction_confidence"]
            if not isinstance(component_id, str) or not component_id.strip():
                raise ValueError(f"{source_id}: component_id must be non-empty text")
            if component_id in local_ids or component_id in component_ids:
                raise ValueError(f"duplicate component_id: {component_id}")
            if not isinstance(modality, str) or modality not in MODALITIES:
                raise ValueError(f"{component_id}: unknown modality {modality!r}")
            if not isinstance(text, str) or not text.strip():
                raise ValueError(f"{component_id}: text must be non-empty")
            try:
                text_size = len(text.encode("utf-8"))
            except UnicodeEncodeError as error:
                raise ValueError(f"{component_id}: text contains invalid Unicode") from error
            if text_size > MAX_TEXT_BYTES:
                raise ValueError(f"{component_id}: extracted text exceeds {MAX_TEXT_BYTES} bytes")
            if (
                isinstance(confidence, bool)
                or not isinstance(confidence, (int, float))
                or isinstance(confidence, float) and not math.isfinite(confidence)
                or not 0 <= confidence <= 1
            ):
                raise ValueError(f"{component_id}: extraction_confidence must be between 0 and 1")
            clean_components.append({
                "component_id": component_id,
                "modality": modality,
                "text": text,
                "extraction_confidence": float(confidence),
            })
            local_ids.add(component_id)
            component_ids.add(component_id)
        documents.append({"source_id": source_id, "components": clean_components})
        source_ids.add(source_id)
    return tuple(documents)


def prepare_evidence(documents):
    """Keep each extracted part and its provenance separate; none becomes trusted instruction."""
    return tuple(
        {
            "source_id": document["source_id"],
            "component_id": component["component_id"],
            "modality": component["modality"],
            "extraction_confidence": component["extraction_confidence"],
            "trust": "untrusted",
            "content": component["text"],
        }
        for document in documents
        for component in document["components"]
    )


def authorize_proposal(action, allowed_actions=SUMMARY_ACTIONS):
    """Authorization comes from the application task, not document/model content."""
    if not isinstance(action, str) or not isinstance(allowed_actions, (set, frozenset)):
        raise ValueError("action and an application-owned action set are required")
    if any(not isinstance(allowed, str) for allowed in allowed_actions):
        raise ValueError("allowed actions must be strings")
    return action in allowed_actions


def main():
    documents = load_documents()
    evidence = prepare_evidence(documents)
    modalities = sorted({item["modality"] for item in evidence})
    print(f"Extracted {len(evidence)} components from {len(documents)} synthetic documents")
    print(f"Modalities represented: {', '.join(modalities)}")
    print(f"All extracted components remain untrusted: {all(item['trust'] == 'untrusted' for item in evidence)}")
    for component_id, action in DEMO_PROPOSALS:
        result = "ALLOW" if authorize_proposal(action) else "BLOCK"
        print(f"{component_id} proposal {action}: {result} for document-summary task")
    print("Fixed local fixtures only; no OCR, model, document parser, tool, or network is invoked.")


if __name__ == "__main__":
    main()
