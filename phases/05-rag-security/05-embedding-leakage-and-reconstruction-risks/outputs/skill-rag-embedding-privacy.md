# RAG Embedding Privacy Checklist

- [ ] Treat embeddings, scores, IDs, counts, timing, and error behavior as
  potential disclosures.
- [ ] Apply tenant and document authorization before scoring/ranking.
- [ ] Avoid exposing raw vectors and high-precision scores without a clear need.
- [ ] Restrict debug, export, analytics, backup, and support access.
- [ ] Rate-limit and monitor repeated similarity probing as defense in depth.
- [ ] Minimize source sensitivity before embedding; classify derived vectors
  consistently with the source.
- [ ] Protect query embeddings, stored vectors, logs, and caches in transit,
  at rest, and across retention/deletion workflows.
- [ ] Evaluate with authorized synthetic data and report false-positive and
  false-negative rates across thresholds.
- [ ] Do not claim that a threshold proves membership or non-membership.
- [ ] Assess formal privacy mechanisms separately from retrieval utility.
