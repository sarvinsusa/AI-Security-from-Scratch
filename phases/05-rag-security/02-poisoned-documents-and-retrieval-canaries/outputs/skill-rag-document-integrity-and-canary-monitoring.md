# RAG Document Integrity and Canary Monitoring

## Ingestion

- [ ] Authenticate the publisher through a trusted channel; never trust a
  publisher name supplied by the document itself.
- [ ] Compare content to an independently managed digest/signature manifest.
- [ ] Bind document ID, publisher, version, parser version, and digest together.
- [ ] Quarantine unknown, changed, malformed, oversized, or duplicate inputs.
- [ ] Review content safety separately from provenance and integrity.
- [ ] Keep manifest updates auditable and require appropriate approval.

## Retrieval and response

- [ ] Treat authorized retrieved text as untrusted input to the model.
- [ ] Monitor canaries at retrieval and response boundaries.
- [ ] Remove a known decoy from model context and alert on its retrieval.
- [ ] Store only bounded alert metadata; avoid broad logging of marker values.
- [ ] Investigate expected test hits and false positives without inferring identity.
- [ ] Keep tool authorization independent of retrieved instructions.

## Limits

- [ ] Do not treat a digest as proof of truth, safety, freshness, or access rights.
- [ ] Do not treat absence of a canary hit as proof of absence of poisoning.
- [ ] Rotate and scope synthetic markers; account for chunking and transformations.
- [ ] Re-review content and provenance whenever a trusted snapshot changes.
