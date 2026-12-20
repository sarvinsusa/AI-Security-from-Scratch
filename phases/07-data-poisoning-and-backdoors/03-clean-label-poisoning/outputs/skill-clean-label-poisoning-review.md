# Clean-Label Poisoning Review Checklist

- [ ] Compare raw-source evidence with the model-visible representation.
- [ ] Identify lossy transformations that can create cross-class feature collisions.
- [ ] Audit class-conditional clusters and contributor concentration.
- [ ] Keep source-reviewed labels and review evidence separate from model features.
- [ ] Apply contributor limits using trusted identities; assess Sybil/collusion risk.
- [ ] Preserve source-separated held-out examples for targeted evaluation.
- [ ] Report targeted error and clean utility separately from aggregate accuracy.
- [ ] Re-run checks after changes to labels, sampling, or feature extraction.
- [ ] Treat a verification flag as metadata, not proof of truth.
