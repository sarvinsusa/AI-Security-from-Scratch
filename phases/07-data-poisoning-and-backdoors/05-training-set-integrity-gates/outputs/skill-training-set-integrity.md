# Training-Set Integrity Gate Checklist

- [ ] Keep the expected manifest in a separately trusted release boundary.
- [ ] Bind schema, release ID, row count, digest, and ordered canonical content.
- [ ] Verify integrity both in CI and immediately before training.
- [ ] Reject malformed rows, duplicate IDs, invalid labels, and oversized text.
- [ ] Keep entities/groups isolated across train, validation, and test splits.
- [ ] Check exact and near-duplicate leakage across partitions.
- [ ] Version source snapshots, parsers, transforms, label schemas, and split logic.
- [ ] Preserve a held-out evaluation set outside training and tuning.
- [ ] Treat digest validity as integrity evidence, not data-quality assurance.
- [ ] Pair the gate with provenance, contributor, rights, privacy, and safety reviews.
