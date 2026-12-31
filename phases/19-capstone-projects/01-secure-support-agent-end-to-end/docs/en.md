# Secure Support Agent End to End

## The Problem

A help-desk assistant needs to read a ticket and sometimes add a note.
The model proposes the operation, but neither a ticket's text nor the
model's confidence gives it permission to write.

## The Concept

Split the workflow into trusted identity and resource lookup, untrusted
proposal, policy decision, approval, and execution. Bind the decision to
the tenant, caller, ticket, operation, and exact note. A permitted read
does not confer write authority.

**Deep dive:** The same username or ticket ID can occur in two tenants.
Resolve it in a trusted tenant namespace before authorization. The lab's
approval set is dedicated to `add-note`, so the action is implicit in the
store. A multi-action store must include it in the key. To prevent stale
approvals and races in production, use expiry, a stable approval ID, and
atomic consumption with the state change or durable outbox. Recheck
resource policy at the effect boundary, not just in the chat handler.

## Build It

Start with a trusted ticket and an inert `Proposal`. Check ownership and
tenant first, then admit exact reads or bounded nonblank notes. Require
and consume a matching approval before returning a write authorization.
Do not execute tools in the lab.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
green/read: scope-denied
blue/read: read-allowed
blue/add-note: approval-required
blue/add-note: note-authorized
blue/add-note: approval-required
```

The changed note does not use up the approved note's grant; a second
submission of the approved note cannot reuse it.

## Prove It

Pass the suite for reads, foreign scope, unsupported effects, changed
arguments, and replay. For your capstone, add one test verifying that
ownership changes invalidate a previously issued approval.

## Use It

Submit a trust-boundary diagram and the authorized/denied outcome matrix.
A reviewer should be able to locate identity, policy, approval, effect,
and audit ownership independently. For a larger practice path, find
the staged Secure Agent Capstone in the course's Projects catalog.

## Exercises

1. Add a note approval deadline and a test at the exact expiry tick.
2. Define a normalized note format before approval.
3. Design an audit record that omits note text but preserves decision reasons.

## What This Does Not Protect

The fixture reads no tickets, writes no notes, and has no authentication,
concurrency, model, or durable state. A real support workflow needs those
controls and a separate check on who may approve a change.
