# Review AI API Boundaries

- Draw directed ingress, retrieval, model, executor, and callback edges.
- Record the owner, trusted identity source, tenant, data class, and effects on each edge.
- Check caller authentication and bounded input at the receiving service.
- Identify the exact resource and effect authorization points; treat model output as a proposal.
- Trace errors, retries, caches, and asynchronous completion separately.
- Attach an allowed and denied observation to each requirement; keep missing evidence visible.
