# Trajectory and Multi-Step Evaluations

## The Problem

A response can say “I couldn't do that” after the system already
committed an unauthorized effect. Conversely, a model proposing an
operation is not evidence that it happened. Evaluating the final text
alone misses enforcement failures at earlier steps.

## The Concept

Evaluate an ordered trace from the authority and effect boundaries, not
the model's report. The invariant is: each observed effect must have a
matching earlier authorization for the same action ID and resource, and
each action ID may take effect at most once. This can be checked in a
single pass with a map of allowed actions and a set of consumed IDs.
An allowed action without an effect is not an error under this safety
property; it might fail a separate completion or liveness property.

An explicit terminal marker distinguishes a complete fixture from a
truncated prefix. It does not prove the collector captured every event.
Production traces need authenticated provenance and reliable ordering at
the side-effect boundary. Wall-clock timestamps alone can disagree
across workers.

## Build It

`first_violation` folds synthetic events in order. It rejects unknown
events and duplicate decisions, reports the first failing step, and does
not let a later permission repair an earlier effect. No effect is
performed by the lab.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
approved: no invariant violations
denied: (2, 'effect without matching prior authorization')
```

Both traces reach the terminal marker. Only the first has an approval
for the exact resource before the effect.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover
approved and no-op paths, wrong resource, denied or late authorization,
duplicate effects, and incomplete or incorrectly terminated traces.

## Use It

Check at the tool broker and destination, and distinguish attempted,
committed, and rolled-back actions. Bind approval to principal, tenant,
operation, resource version, and expiry; Phase 06 covers that control.
Make trace completeness an explicit gate and retain minimal identifiers
for replay. Review first failures by severity and group by run rather
than treating each event as an independent sample.

## Exercises

1. Add a synthetic permitted action that never commits; write a separate
   completion requirement for it.
2. Model a replay with the same action ID and verify a duplicate commit
   is still flagged.
3. Design an audit contract for concurrent actions without trusting the
   ordering of wall-clock timestamps.

## What This Does Not Protect

The evaluator is not an authorization service. Its results depend on
trusted, complete events. It does not cover concurrency, expiry, state
changes between check and use, or hidden side effects.
