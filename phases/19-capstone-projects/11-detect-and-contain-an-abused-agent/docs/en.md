# Detect and Contain an Abused Agent

## The Problem

An agent is logging repeated denials. One entry was delivered three
times, and a different tenant's agent has the same name. Counting
raw rows can falsely escalate; counting only denials can miss an
actual unauthorized effect.

## The Concept

Scope audit decisions to tenant, agent, and a bounded window. Deduplicate
by trusted event identity. Treat repeated denied attempts as evidence
for investigation and a confirmed unauthorized committed effect as a
stronger reason for an isolation request.

**Deep dive:** Separate sightings, verdicts, and downstream effects.
An executor commit is stronger evidence than the model proposing an
action. Source trust, event identity, and window completeness matter:
retries must not inflate counts, conflicting outcomes for one ID are a
data quality failure, and no alert does not prove no incident.
Contain the affected boundary through an authorized owner, verify the
isolation effect, and preserve relevant audit data.

## Build It

Filter one tenant/agent window, validate decisions, and collapse
identical deliveries while rejecting conflicting IDs. Request isolation
on a confirmed unauthorized effect; otherwise investigate at least
three distinct denials. Return a recommendation only.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
routine: no-rule-in-observed-window
repeated denials: investigate-denials
confirmed effect: request-isolation
```

The confirmed effect takes precedence over the repeated-denial rule.

## Prove It

Tests cover repeated delivery, the exact threshold, confirmed effects,
foreign tenant and agent scope, and conflicting IDs. Add a test where
three denials and a confirmed effect appear together.

## Use It

Submit a decision table and an incident handoff describing scope,
evidence references, authorized response, and verification of isolation.
Use Phase 16 for rule quality and Phase 17 for incident authority.

## Exercises

1. Add independent evidence for incomplete or late telemetry.
2. Define scoped recovery criteria after the boundary is isolated.
3. Record a verification result for a proposed containment action.

## What This Does Not Protect

The lab neither executes actions nor automatically isolates workloads.
It trusts the provided audit window and does not authenticate the
producer or bound event-time lateness.
