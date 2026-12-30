# Human Review Queues and Evidence

## The Problem

A review button is not a control unless the system can tell who decided,
what evidence they reviewed, and whether the decision is still valid.
Approving an earlier version must not authorize newly substituted content.
A case that times out is not an approval.

## The Concept

Model review as a state transition: `pending -> approve | reject`.
The assigned reviewer must differ from the submitter. The deadline is
exclusive, and the reviewed evidence is bound by its SHA-256 digest.
Digest equality identifies the bytes; it does not authenticate the
reviewer or prove the bytes accurately describe the action.

Separate **review** from **execution authorization**. A production review
may inform an authorization decision, but execution still needs current
policy, exact request identity, and a one-use approval (Phase 06).
Persist the terminal transition atomically against the stored ticket
version; two writers must not independently decide the same pending case.

## Build It

`submit` takes bounded, synthetic evidence and creates a ticket without
retaining the raw bytes. `resolve` checks assignment, state, deadline,
and evidence digest before returning a new immutable ticket. The caller
must supply authenticated identities and persist the returned state; the
lab does not implement a concurrent queue backend.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
initial decision: None
review decision: reject
different evidence: evidence changed
```

The assigned analyst resolves the original evidence, but a modified
copy cannot be approved even when the reviewer and deadline match.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover both
terminal choices, review independence, repeat decisions, replacement
evidence, the deadline boundary, and the evidence size cap.

## Use It

Store only the minimum evidence needed to decide, in restricted storage
with expiry. Give analysts a stable policy version, reason codes, and
references to authoritative events. Set time limits by severity and
monitor oldest pending age, not just queue depth. Require explicit queue
handoffs and hold on timeout or unavailable reviewers rather than
auto-approving.

## Exercises

1. Implement a terminal expired state that never implies approval.
2. Draft a reviewer view that shows relevant facts without raw prompts.
3. Describe how a database compare-and-swap prevents competing decisions.

## What This Does Not Protect

The lab has no durable queue, reviewer authentication, or enforcement
endpoint. It cannot prevent a caller from resolving an old copy if the
caller does not enforce persistence and versioning.
