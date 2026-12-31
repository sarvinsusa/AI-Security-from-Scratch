# Continuous Assurance and Control Ownership

## The Problem

The release review passed, but the deployed policy has since changed.
A monitoring job still reports yesterday's successful test. The
control has neither valid evidence for the current revision nor a clear
path to recover it if the owner leaves.

## The Concept

Maintain a control inventory with a named accountable owner, deployed
scope and revision, verification cadence, and response on failure.
Reverify on change and at a regular interval. Keep missing and overdue
evidence distinct from an actual failed control.

**Deep dive: freshness has both a time and a scope dimension.** A current
date on evidence for an old revision cannot qualify. A matching result
is accepted only until its age reaches the cadence. Consume the latest
authoritative result, not the most recent success; otherwise a known
failure is hidden. In production pair periodic verification with
trigger-based checks for failed jobs, changes in configuration, and
owner handoffs. Archive evidence and record exceptions separately so
the observed state is not overwritten by a risk decision.

## Build It

`state` requires a positive cadence and an owner. It rejects missing or
wrong-revision verification and invalid times, then distinguishes a failed
check from an overdue passing check. Only matching recent passes are
`current`.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
before deadline: current
at deadline: overdue
previous revision: verification-required
```

Recent evidence for a prior deployment cannot renew a current control.

## Prove It

Tests cover the exact renewal deadline, absent or stale verification,
current failure, missing ownership, and invalid timing inputs.

## Use It

Assign a primary and backup team contact. Track controls needing immediate
action separately from those needing fresh evidence. Attach the verification
procedure, runbook, and escalation criteria, then review missed runs and
changes as part of normal release operations.

## Exercises

1. Design an owner handoff that preserves accountability.
2. Add an event-triggered verification after a configuration change.
3. Define what should page immediately versus create scheduled follow-up.

## What This Does Not Protect

The fixture does not schedule jobs, discover deployed revisions, or
authenticate records. Verification is sampled; a passing check does not
prove that the control worked continuously between observations.
