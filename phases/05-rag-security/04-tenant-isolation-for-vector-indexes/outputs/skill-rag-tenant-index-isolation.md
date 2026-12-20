# RAG Tenant Index Isolation

- [ ] Derive tenant identity from verified server-side authentication.
- [ ] Select tenant namespace server-side; reject missing scope, never go global.
- [ ] Apply tenant and group ACL filters before ranking and top-k.
- [ ] Scope credentials and administrative operations to least privilege.
- [ ] Treat same-named groups and document IDs as tenant-local.
- [ ] Include tenant, authorization scope, index version, and query options in
  cache keys.
- [ ] Bind ingestion, metadata, source IDs, backups, logs, metrics, and
  deletion jobs to tenant identity.
- [ ] Test cross-tenant negative cases and stale/mismatched tenant metadata.
- [ ] Assess side channels, control planes, and privileged operators separately.
- [ ] Test actual vector-store filter behavior rather than assuming adapter
  semantics.
