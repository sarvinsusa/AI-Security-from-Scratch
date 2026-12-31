# Delete, Retention, and Stale-Context Guarantees

## The Problem

Deleting a source row does not necessarily remove its chunks, embeddings,
retrieval caches, summaries, exports, or queued indexing jobs. An asynchronous
purge creates a dangerous interval: the user has asked for deletion, but a
stale derived copy can still be retrieved. A delayed worker can even recreate
that copy after the cleanup job finishes.

## The Concept

Separate the **logical security guarantee** from **physical erasure**:

1. Record a durable tombstone before asynchronous cleanup begins.
2. Make retrieval, cache reads, and indexing jobs check the tombstone.
3. Invalidate caches and prevent stale jobs from re-creating derivatives.
4. Purge originals and derived records idempotently; retry safely.
5. Retain only the minimal deletion evidence required by policy.

A tombstone can immediately make data unavailable to the RAG path while
physical deletion proceeds. It is not equivalent to erasing every backup or
external processor. Document the deletion boundary, completion target,
exceptions, and retention schedule clearly.

## Build It

Make the tombstone authoritative for serving independently of async purge.

## Hands-On Lab

Predict which changes first: visibility or physical removal of derivatives.
Run locally from this lesson directory:

```bash
python3 code/main.py
```

Expect `Immediately after tombstone retrieval: ()` and
`Other tenant unaffected: ('doc-1',)`. This distinguishes scoped serving
denial from eventual deletion.

The local store tracks a source, chunk, vector reference, tenant-scoped cache,
tombstone, pending purge, and minimal audit events. The demo shows immediate
retrieval denial after tombstoning, cache invalidation, an unaffected
different tenant, and eventual purge.

The worker calls `complete_purge` more than once safely. `index_derivatives`
checks that the source still exists at the same version and is not tombstoned,
so a delayed indexing job cannot resurrect a deleted source. In production,
use durable transactions/outbox patterns and conditional writes or generation
numbers to make the same invariant hold across concurrent services.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests check immediate stale-context rejection, cache invalidation, physical
purge of source and derivatives, idempotent retry, late-index-job rejection,
orphan tombstones, and tenant-scoped deletion.

## Use It

Map every data lineage edge: original object store, extracted text, chunks,
embeddings, summaries, caches, search replicas, analytics, backups, logs,
evaluation datasets, and third-party processors. Associate each copy with a
stable tenant/document/version reference so a deletion job can find it.

The deletion request should change authorization state first. Retrieval must
consult that authoritative state or a strongly consistent tombstone before
using cached or indexed results. Cleanup jobs should be retryable, observable,
and bounded; report partial failures instead of declaring success early. A
late or replayed ingestion event should include a source generation and be
rejected if it predates the tombstone.

Define distinct states such as `requested`, `unavailable`, `purging`,
`complete`, and `exception/retained`. Keep deletion audit evidence small and
avoid retaining the deleted content merely to prove deletion. Backups and
legal retention may have different expiry rules; disclose these limits and
ensure restore procedures reapply deletion tombstones before serving traffic.

## Exercises

1. Add a version/generation field and simulate an out-of-order old indexing
   event arriving after a newer version is published.
2. Add a failed vector-store purge and expose `purge_pending` plus an explicit
   error rather than returning a success-shaped response.
3. Add a backup restore path and replay tombstones before opening retrieval.

## What This Does Not Protect

The lab is a single-process model without a database transaction, distributed
queue, backup system, or external processor. It demonstrates application
invariants, not cryptographic erasure or compliance certification. Physical
deletion may be delayed by backups, legal holds, replicas, or vendor
retention. A tombstone must itself be protected from rollback and must not
silently expire before every derived copy is handled. This is a consistency
and data-governance problem as well as an API operation.
