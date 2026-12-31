# Build an Agent Audit and Approval System

## The Problem

A reviewer grants permission to publish report 7. The agent later
proposes publishing report 8, or repeats report 7 after the approval
was used. A generic "approved" flag cannot distinguish these requests.

## The Concept

Bind approval to a structured call and trusted reviewer, limit its
validity, and consume it once. Audit the decision with bounded reason
codes rather than storing full arguments, credentials, or receipts.

**Deep dive:** Separate approval from authorization. In a real system
the executor still needs current object permissions and verified reviewer
authority, not just a different reviewer string. Atomically consume the
receipt with a durable effect reservation; retries should refer to the same
reservation and not create new work. A durability design must handle the
crash between the decision and effect. Retain authorized correlation IDs,
and distinguish policy authorization from a confirmed commit.

## Build It

Accept only `publish`; map unknown action text to a fixed audit token.
Match the entire call, require independent review, and reject use at or
after expiration. A wrong target does not consume the receipt. On a
passing decision, remove it and emit only `action` and `result`.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
{'action': 'publish', 'result': 'wrong-scope'}
{'action': 'publish', 'result': 'authorized'}
{'action': 'publish', 'result': 'missing-or-used'}
```

The audit remains useful without exposing the actor, target, or receipt.

## Prove It

Tests cover scope, expiration, independence, replay, audit shape, and
non-echo of unknown action text. Add a tenant to the call and verify a
same-name principal in another tenant cannot consume the receipt.

## Use It

Submit an approval state diagram, a minimized audit schema, and a
description of the transaction boundary. Review whether an audit record
reports a decision or an actual completed effect.

## Exercises

1. Add a policy version to approval scope.
2. Define durable retry semantics for an already consumed approval.
3. Design a safe audit correlation reference.

## What This Does Not Protect

The in-memory lab does not authenticate reviewers, persist events, verify
object permissions, publish reports, or coordinate concurrent requests.
