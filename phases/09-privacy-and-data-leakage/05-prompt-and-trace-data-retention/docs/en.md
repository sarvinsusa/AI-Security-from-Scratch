# Prompt and Trace Data Retention

## The Problem

A prompt can be absent from the application log but survive in span
attributes, tool arguments, error reports, exporter queues, backups, or
provider diagnostics. A deletion screen tells the user little about these
copies. Retention must be enforced where each copy is written and read.

## The Concept

Minimize before the storage boundary. Use a positive field allowlist and
validated values, rather than recursively stripping field names that a
future library might change. A deadline is a policy on visibility:
`now < expires_at`. Expiry blocks reads even if a cleanup job is late;
purging removes the expired representation from that store. Subject
deletion has a separate purpose and may need to traverse several stores
before their individual TTLs expire.

## Build It

The in-memory `TraceStore` copies only a known action enum from the event.
Trusted internal trace and subject keys plus the computed expiry are the
only other data retained. The trusted caller supplies monotonic clock ticks.
Duplicate IDs cannot extend an existing row's lifetime; a backwards clock
is rejected. The example is a storage layer, not an authorization API.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
export-safe action: answer
read at expiry: blocked
expired rows purged: 1
```

The prompt canary was never retained. The expiry check denies access while
the row still exists; the subsequent purge reports its removal.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests exercise the
allowlist, denied expiry and subsequent purge, scoped subject deletion,
duplicate IDs, and rollback detection.

## Use It

Inventory collectors, exporters, queues, search indexes, analytics,
support dashboards, backups, and provider contracts. Define TTL per purpose,
check expiry on every read path, and test a synthetic canary across all
authorized copies. Prevent delayed events or restores from resurrecting
deleted data via durable deletion markers and replay rules; schedule and
verify backup ageing separately. Subject keys can still identify people:
restrict joins and log deletion counts instead of sensitive payloads.

## Exercises

1. Test expiry at the last valid tick and the first invalid tick.
2. Design a restore reconciliation check that applies deletions before reads.
3. Document which operational metrics remain possible with no raw prompts.

## What This Does Not Protect

An in-memory purge is not secure erasure, a deletion receipt, or proof of
provider or backup deletion. The store is single-process and does not
handle legal holds, distributed clocks, or late writes after user deletion.
