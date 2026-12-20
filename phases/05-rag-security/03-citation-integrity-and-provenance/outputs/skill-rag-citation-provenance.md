# RAG Citation Provenance Checklist

- [ ] Keep retrieval records as structured, server-owned data.
- [ ] Bind each citation to retrieved chunk ID, source ID, version, and exact
  content digest.
- [ ] Validate that the quoted text occurs within the exact retrieved chunk.
- [ ] Bind the check to the current request and trusted authorization scope.
- [ ] Reject citations for chunks not returned to this request.
- [ ] Derive source links from a trusted server mapping, not model URLs.
- [ ] Bound quote lengths, citation counts, and logged evidence.
- [ ] Distinguish provenance validity from source truth and semantic entailment.
- [ ] Re-check access when serving previews or full source documents.
- [ ] Record model, prompt, source, and validation versions where audit needs
  justify the privacy and retention cost.
