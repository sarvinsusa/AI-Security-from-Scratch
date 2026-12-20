# Tenant and Cache Isolation

## The Problem

An exact prompt such as “summary” can mean different things to two tenants.
If a response cache keys on prompt alone, a hit can return data from another
tenant; even tenant-only scoping can expose data after a user's grant is
revoked. A cache hit is a data read, not an authorization decision.

## The Concept

First derive tenant and principal from authenticated context. Authorize the
specific resource using current policy before checking for any cached result.
Then scope the key by all inputs that affect the result or its audience:
identity, resource, source revision, prompt, and model version in this lab.
Revision changes invalidate by making old keys unreachable; that is distinct
from eviction or privacy deletion of their stored values.

## Build It

`ResourceCache.read` checks the caller's current grant, loads the current
revision from the tenant-scoped source, and looks up a structured tuple key.
The simulated generator includes a different synthetic value per tenant.
The caller must supply a verified `Identity`; a dataclass is not a
credential. A concurrent deployment needs consistency between policy,
resource snapshots, and the final release of data.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
A miss: summary: A-fixture
A hit: summary: A-fixture
B miss: summary: B-fixture
revoked reader: blocked before lookup
```

The same prompt and user name in tenant B do not reuse tenant A's entry.
Tenant A's formerly permitted user cannot retrieve the warm entry.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests distinguish
authorized hits, tenant and principal separation, revocation, and independent
invalidation by model version or source revision.

## Use It

Cover caches at each layer: gateway, application, retrieval, model prompt,
and CDN. Use private or no-store responses where sharing is inappropriate;
disable global semantic reuse for sensitive content unless its authorization
and equivalence guarantees are explicit. Include any relevant policy or
source dependency versions, coordinate grant changes with serving, and
evict values on deletion or expiry. Avoid writing raw prompt keys to logs;
hashes of low-entropy prompt material are not anonymization.

## Exercises

1. Add policy version to the cache namespace and test an upgrade.
2. Test denial after removing a source, even while an older entry remains.
3. Design a deletion index that evicts entries derived from a resource.

## What This Does Not Protect

The lab has no shared backend, semantic search, eviction, or concurrency
control. Tenant-scoped keys alone do not prevent timing leaks, storage
operator exposure, broken authentication, or an authorization race.
