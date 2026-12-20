# RAG Deletion and Retention Checklist

- [ ] Map originals and every derived copy: parser output, chunks, vectors,
  summaries, caches, replicas, analytics, exports, logs, backups, and vendors.
- [ ] Persist a tombstone before asynchronous cleanup; deny retrieval immediately.
- [ ] Invalidate tenant-scoped caches and re-check tombstones on cache reads.
- [ ] Reject delayed/replayed indexing jobs using source generation/version.
- [ ] Make purge steps idempotent, retryable, observable, and scoped by tenant.
- [ ] Verify source and all derived stores are purged before reporting completion.
- [ ] Reapply deletion tombstones before serving traffic after backup restore.
- [ ] Define retention, legal-hold, backup expiry, and third-party limits explicitly.
- [ ] Keep audit evidence minimal; do not retain deleted content as proof.
- [ ] Protect tombstones from rollback or expiry before cleanup is complete.
