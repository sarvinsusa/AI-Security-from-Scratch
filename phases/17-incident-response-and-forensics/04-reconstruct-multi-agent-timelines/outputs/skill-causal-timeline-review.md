# Review a Multi-Agent Timeline

- Preserve original timestamps and producer identifiers.
- Join by scoped trace and verified parent references.
- Reject duplicate IDs, unknown parents, and cycles as evidence gaps.
- Use causal order; do not infer concurrency from layer membership.
- Maintain a separate list of missing or uncertain events.
