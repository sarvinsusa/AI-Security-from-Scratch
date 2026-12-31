# Build a Multi-Tenant RAG Security Gateway

## The Problem

One vector index holds chunks for multiple tenants. The best-scoring
chunk belongs to another tenant. Ranking globally and removing
disallowed chunks afterward can lose legitimate results even if filtered
content never reaches the model.

## The Concept

Use verified tenant and actor context to constrain the candidate set.
Intersect tenant ownership, ACL, and quarantine state before ranking
and limiting output. Reference each citation by a scoped identity,
not an unqualified chunk name.

**Deep dive:** `top_k(filter(S))` is not `filter(top_k(S))`.
With limit 1 and a foreign top score, the second expression returns nothing.
Pre-filtering preserves utility without spending a ranking slot on a hidden
candidate. Bind scoped citation IDs to immutable content versions in a
real gateway, and recheck permission before hydrating or showing the cited
content. A revoked permission must invalidate cached results; isolate
caches by tenant, authorization state, and index revision where applicable.

## Build It

Enforce a bounded limit, form the eligible candidate set, then sort by
descending score with stable ID tie-breaking. Return `(tenant, chunk_id)`
pairs only. The fixture assumes unique chunk IDs within each tenant.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
citations: [('blue', 'allowed')]
unapproved reader: []
```

The foreign and quarantined records outrank the allowed one but never
enter the ranked set.

## Prove It

Tests cover same-ID rows across tenants, ACLs, quarantine, score and tie
ordering, and limit bounds. Add a test for a previously permitted reader
whose ACL has been revoked.

## Use It

Submit a retrieval pipeline and prove where filtering happens with a
top-k witness. Show where a revoked citation stops and how cached
authorization is handled. For staged grading, find Secure RAG Gateway
in the course's Projects catalog.

## Exercises

1. Add a content version to scoped citation identities.
2. Record denial metrics without revealing foreign candidate counts.
3. Design an authorization-aware cache key and revocation rule.

## What This Does Not Protect

No vector store, model, citation hydration, or cache is used. The fixture
does not guarantee isolation in an approximate-nearest-neighbor index or
eliminate timing side channels.
