# Review Retrieval and Tool Authorization

- Derive user and tenant from verified context.
- Pre-filter candidates by tenant and read policy before ranking or context assembly.
- Resolve the canonical tool target in a tenant-scoped namespace.
- Evaluate current policy for the exact action; do not reuse read authority for edits.
- Bind write authorization and mutation to the same policy state.
- Test same-ID isolation, revocation, missing records, and allowed access.
