# Production Readiness Reviews

## The Problem

The candidate meets its functional requirements, but no one has confirmed
who responds to alerts or that it can be restored. A checklist with
checked boxes cannot distinguish current evidence from a stale review.

## The Concept

A production readiness review checks whether a team can detect, contain,
and recover from failure as well as deploy successfully. Tie each
required control to an owner, the candidate bundle, an observed result,
and a validity window.

**Deep dive: confirm evidence, then make a decision under uncertainty.**
An alert dashboard is not proof an on-call route works. A backup job
is not proof of successful restore. Ask for recent, scoped evidence
such as a notification drill, a tested rollback, and an observed
telemetry signal. Make gaps and compensating decisions visible; don't
convert a recorded exception into a permanent pass. If multiple runs
exist, use an authoritative current result or explicit supersession so
an older pass cannot conceal a newer failure.

## Build It

`review` accepts an already resolved set of trusted evidence records:
each required control needs a passing record for this bundle, an owner,
and a validity window with `issued <= now < expires`. Return all
missing controls in a repeatable order.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
tick 9: ready for review
tick 10: recovery
```

At the exclusive expiry tick, the recovery evidence no longer qualifies;
the two other controls remain current.

## Prove It

Tests cover valid evidence, deadline boundaries, wrong bundle, missing
owner or failed check, and future-issued records.

## Use It

Require the Phase 15 recovery rehearsal and a Phase 16 test notification
with a documented response owner. Record the approval and any conditions;
recheck readiness before deployment if the bundle or evidence changes.

## Exercises

1. Model a drill that proves an alert reaches the active on-call.
2. Add a separately owned capacity limit to the review profile.
3. Define how evidence is superseded after a failed drill.

## What This Does Not Protect

The checker does not perform an operational drill, resolve contradictory
records, or approve a release. The required set is illustrative and not a
complete readiness program.
