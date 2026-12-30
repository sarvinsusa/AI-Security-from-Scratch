# Per-Resource Authorization at Retrieval and Tool Time

## The Problem

An agent can read a report and propose editing it minutes later. Another
tenant can have a report with the same local ID, and the original resource
owner can revoke edits while the agent is thinking. A successful retrieval
is evidence of neither present authority nor write permission.

## The Concept

Authorization is a decision over principal, action, resource, and context,
not an annotation on a model response. At retrieval time select only
resources the principal may read, before ranking and injecting context. At
tool time resolve the proposed target from trusted tenant context and apply
the current policy for the exact action. A read permission and an edit
permission are independent.

**Deep dive: stable identifiers and time-of-check vs. time-of-use.** In a
tenant-scoped namespace, the identity of `report` is `(tenant, report)`, not
the visible display label. Resolve aliases and enforce canonical IDs before
checking ownership. If ranking happens against a global set before filtering,
unauthorized items can consume top-k positions; even when no document is
returned, counts and latency can reveal facts about the shared index. Prefer
tenant- and ACL-constrained candidate selection, then recheck before
materializing content. This builds on Phase 05's retrieval isolation.

An edit check returns a verdict, not a durable permission. To prevent stale
write decisions, enforce the check with the mutation in one transaction or
use a conditional write that depends on the authorized resource and policy
versions. An upstream approval may still be required, but does not displace
this final decision.

## Build It

`retrieve` yields only IDs whose tenant matches and whose readers include the
caller. `may_edit` looks up the current record by `(tenant, resource_id)`,
checks that the stored identity agrees with the lookup key, and uses
`editors`, not `readers`. A missing or inconsistent record is a denial.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
retrieved: ['report']
edit before policy change: True
edit after policy change: False
```

Both tenants have a `report` record and the same reader name; only one ID is
returned. Removing the editor leaves read rights unchanged, but prevents
the next edit authorization.

## Prove It

Tests isolate foreign tenants, private resources, missing targets, and
mismatched records. The revocation test deliberately preserves read access
and proves the edit gate does not reuse that decision.

## Use It

Keep tenant and principal outside the model's tool arguments. Scope cached
results to principal and authorization version, or recheck on read. Record
the action and policy version without logging unauthorized object contents.
At public boundaries avoid reason codes that distinguish a hidden object
from a nonexistent object where that difference would disclose existence.

## Exercises

1. Add an allowed reader who is not an editor.
2. Test two tenants with identical resource IDs and opposite edit policies.
3. Sketch a conditional mutation that rejects a changed policy revision.

## What This Does Not Protect

The data structures are trusted in-memory fixtures. No search index,
database transaction, cache, ownership transfer, or policy consistency is
implemented. Revocation cannot erase resource contents already sent to a
model or user; manage retained context separately.
