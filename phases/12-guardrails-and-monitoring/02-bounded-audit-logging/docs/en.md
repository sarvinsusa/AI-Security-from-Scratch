# Bounded Audit Logging

## The Problem

Good incident evidence is useful only if it survives the incident. Dumping
every prompt and tool response into an audit sink turns that sink into a
second sensitive database. Logging without a storage limit can also compete
with the service for resources when traffic spikes.

## The Concept

Start from a positive schema: record a service-issued ID, a controlled
decision, and a reason from the vocabulary for that decision. Do not depend
on a sanitizer to find secrets inside unlimited free text. Validate before
serialization, encode a single JSON record, include the newline delimiter
in its byte cost, and admit it only if the entire record fits.

Distinguish three bounds: per-event size, pending queue capacity, and
retained storage. The lab's fixed vocabulary and ID limit bound event size;
its byte budget bounds retained serialized data. It raises on overflow
before writing anything. A production decision about saturation belongs in
policy: an operation requiring audit evidence may need to stop before its
side effect, while a lower-risk signal may allow a counted, visible loss.
Neither should silently claim the event was recorded.

## Build It

`AuditLog.append` accepts only scalar fields selected by the trusted caller.
It builds an ASCII JSON line and compares `used + size` with the configured
budget. A failed append changes neither the existing snapshot nor byte count.
`snapshot` returns bytes; no caller-supplied prompt or message is copied.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
{"decision":"allow","id":"evt-1","reason":"verified"}
audit capacity exhausted; retained bytes: 54
```

The 100-byte budget retains the first 54-byte line. There is not enough
room for the second line, so the first remains intact. Exact fits are allowed.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover
allowed and denied records, exact byte boundaries, overflow atomicity,
oversized IDs, and invalid reason codes.

## Use It

Validate provenance at the ingress boundary: a string that looks like an
ID is not necessarily service-issued. In production, separate access to
the audit sink from workload privileges, enforce retention (Phase 09),
and monitor sink health independently of the workload. Use durable
acknowledgments and integrity evidence where required (Phase 06). The
overflow signal must not rely solely on the already-full sink.

## Exercises

1. Change the budget to `53` and verify no partial line survives.
2. Add a reason code and test it against each decision type.
3. Specify which operations stop when durable audit storage is unavailable.

## What This Does Not Protect

This single-process lab bounds serialized retention, not total heap usage,
snapshot copies, write rate, or process lifetime. It has no durable sink,
clock, retention scheduler, or authorization system.
