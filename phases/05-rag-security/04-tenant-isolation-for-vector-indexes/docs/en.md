# Tenant Isolation for Vector Indexes

## The Problem

Filtering search results after nearest-neighbor ranking is too late: another
tenant's text may already have influenced candidate selection, scores, timing,
or top-k availability. Even when a database supports namespaces, a caller that
can choose an arbitrary namespace can still cross the boundary. Reusing group
names such as `finance` across customers is also unsafe if the filter omits
tenant identity.

## The Concept

The retrieval boundary needs two independent constraints:

1. Select the tenant namespace from a validated, server-side principal.
2. Apply document ACLs inside that namespace **before** ranking and top-k.

Lesson 01 demonstrated ACL pre-filtering. This lesson adds tenant scoping,
same-named groups across tenants, document-ID collisions across namespaces,
and the distinction between an index namespace and an authenticated identity.
The `unsafe_global_search` in the lab is deliberately insecure and exists only
to make the cross-tenant failure visible.

## Build It

Scope candidate generation using the server-owned principal before ranking.

## Hands-On Lab

Predict whether sharing a group name permits cross-tenant retrieval.
Run locally from this lesson directory:

```bash
python3 code/main.py
```

Expect the global preview to show both tenants but `Scoped search tenants: tenant-a`.

The local fixture contains two tenants with a `finance` group and a document
called `payroll` in each. Global search can return both tenants. Scoped search
selects only the authenticated tenant's namespace, intersects the document
groups with the principal's groups, and then ranks the remaining candidates.

The `Principal` is an input contract in this toy program, not an
authentication system. A web service must construct it from verified
credentials and server-side membership, never from a query parameter or
prompt. If the caller cannot establish the principal, retrieval should fail
closed rather than fall back to a global index.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

The tests prove that identical group names do not cross tenant boundaries,
ACL filtering precedes top-k, missing identities return no results or fail
closed, and document IDs can be reused safely in different namespaces.

## Use It

Choose a storage strategy that matches your isolation requirement:

- **Shared index with mandatory tenant metadata filter:** economical, but
  every query path and operational tool must enforce the filter.
- **Per-tenant namespace/collection:** reduces accidental search mixing, but
  still requires authenticated namespace selection and scoped credentials.
- **Separate index or deployment:** provides a stronger operational boundary
  at higher cost, but does not fix a shared cache, backup, log, or control
  plane that ignores tenant identity.

Use the database's native server-side filter and deny requests that omit
tenant context. Bind cache keys, vector IDs, source IDs, audit events, and
deletion jobs to tenant identity. Ensure background jobs and administrative
tools have explicit, audited cross-tenant privileges rather than silently
using an all-tenant service account.

## Exercises

1. Add a shared cache and demonstrate why a cache key must include tenant,
   authorization scope, index version, and query-affecting options.
2. Inject a document whose stored tenant metadata disagrees with its namespace;
   decide whether to quarantine it, reject the search, or emit a security
   event.
3. Compare a shared filtered index with per-tenant namespaces and isolated
   deployments using a threat model that includes backups, logs, metrics, and
   operators.

## What This Does Not Protect

This in-memory fixture does not test a real vector database's filter
semantics, side channels, caches, backups, privileged operators, or concurrent
updates. Namespace isolation does not authenticate the user and cannot stop
an overprivileged service from querying other namespaces. Continue with lesson
05 for embedding and score exposure, and lesson 06 for deletion across
derived stores.
