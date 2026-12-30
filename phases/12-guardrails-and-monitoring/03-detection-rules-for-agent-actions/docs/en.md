# Detection Rules for Agent Actions

## The Problem

A successful tool response does not prove its side effect was permitted.
A maintenance agent may legitimately write to a catalog, but only during
an approved window. Alarming on every write is noisy; trusting the
agent's description of its own action is insufficient.

## The Concept

Compare a normalized **committed effect** from the destination or broker
with a trusted policy snapshot. This lab matches `(agent, action,
target_class)` and applies a half-open change window `[start, end)` to
writes. A version mismatch is a separate finding: the available
snapshot cannot evaluate that record reliably. Rule order gives one
primary reason and prevents stale-policy evidence from being classified
as a proven grant discrepancy.

Use occurrence time for window checks, not arrival time. The distinction
prevents delayed delivery from falsely moving an effect outside a window.
Compare timestamps and grants in a common versioned clock domain.
In production, resolve the effective policy *as of the event* rather
than applying today's policy to historical records.

## Build It

`detect` evaluates each effect exactly once in a supplied batch. It checks
version, the grant tuple, then the write window. Duplicate effect IDs and
invalid windows reject the batch; an empty list means no committed
effects were supplied, not proof of a healthy telemetry stream.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
findings: [('e2', 'outside_change_window'), ('e3', 'grant_mismatch')]
```

The permitted write at tick 10 produces no finding. Tick 20 is outside the
window; a viewer has no write grant even at tick 15.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests exercise
window boundaries, reads, target mismatch, policy mismatch, and duplicates.

## Use It

Consume events from the enforcement or destination boundary, include rule
version and stable evidence references, and separately monitor delivery
gaps. In Phase 11, trajectory tests check earlier authorization and
at-most-once effects; this rule checks committed effects against policy
context. Compare detections with benign controls before enabling paging.

## Exercises

1. Add a read control outside the write window.
2. Define which policy revision should be used for late events.
3. Sketch how to distinguish missing evidence from an observed policy mismatch.

## What This Does Not Protect

Detection occurs after the effect and cannot replace authorization.
The lab trusts its normalized event facts and its policy snapshot. It does
not model forgery, clock drift, multi-tenant grants, or missing upstream logs.
