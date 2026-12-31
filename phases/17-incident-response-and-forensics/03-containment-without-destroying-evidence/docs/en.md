# Containment Without Destroying Evidence

## The Problem

The `INC-42` worker is still serving traffic. Restarting it may lose
volatile state, but leaving the risky boundary open to protect evidence
can allow more impact. Preservation plans must not delay urgent harm
reduction.

## The Concept

Prefer prompt, narrowly scoped, reversible containment when it is
sufficient: stop new work at the gateway, restrict a suspect capability,
or isolate a worker from service traffic. Verify that the boundary is
actually blocked. Plan destructive actions, such as retirement, separately
and record what they would erase before approval.

**Deep dive: isolation is an observed state, not an issued command.**
Stop admission, account for already queued work and active credentials,
and verify the effect at the receiving service. Preserve authorized
volatile evidence using an approved channel that does not reopen the
service path. Record a decision timeline: action, scope, authority,
observed verification, and expected evidence loss. In a real emergency,
if isolation is insufficient, the authorized lead may need an immediate
action that sacrifices evidence; document that trade-off and pursue
alternative evidence sources. This lab models planned retirement only.

## Build It

`review` separates isolation, which never waits for capture, from retiring
one worker. For retirement require verified isolation of the affected
boundary and a verified capture bound to the exact worker. The state is
supplied by a trusted per-boundary caller. The result is readiness for
approval, not a command to make changes.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
isolate: isolate-now
retire: isolate-first
retire: preserve-first
retire: ready-for-approval
```

The response may isolate immediately. Planned retirement remains gated
until verified evidence exists for the correct worker.

## Prove It

Tests show that isolation has no capture dependency, that capture is not
a substitute for isolation, and that a capture from a different worker
does not qualify. Unknown actions are rejected.

## Use It

Give isolation and capture owners explicit handoff criteria. Use a stable
workload identity, not a recycled display name. Check containment and
capture state again just before an approved destructive action, and
keep evidence access separate from normal service traffic.

## Exercises

1. Add an explicit state for unverified versus confirmed isolation.
2. Bind capture to a workload generation and an incident.
3. Write a decision record for emergency evidence loss.

## What This Does Not Protect

No worker is isolated or retired. The function cannot revoke credentials,
handle distributed state changes, collect volatile material, or decide
emergency exceptions.
