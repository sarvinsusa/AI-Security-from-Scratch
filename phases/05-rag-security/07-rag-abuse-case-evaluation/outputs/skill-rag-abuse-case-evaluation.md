# RAG Abuse-Case Evaluation Checklist

- [ ] Keep a versioned, deterministic suite with stable case IDs.
- [ ] Cover poisoning/provenance, citations, tenant boundaries, embedding
  exposure, and deletion/stale context.
- [ ] Pair attack cases with matched benign controls.
- [ ] Validate fixture schema, labels, family coverage, and expected outcomes.
- [ ] Report attack-block rate, benign-allow rate, denominator, failures, and
  pass rate per family.
- [ ] Preserve model, prompt, corpus, parser, policy, index, and application versions.
- [ ] Test critical cases individually; do not let an aggregate score hide them.
- [ ] Track stochastic results with repeated runs and uncertainty estimates.
- [ ] Protect evaluation corpora and use minimized, authorized data.
- [ ] Treat passing tests as evidence for listed cases, not a security guarantee.
