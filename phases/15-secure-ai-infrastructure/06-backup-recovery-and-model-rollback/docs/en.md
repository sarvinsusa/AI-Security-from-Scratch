# Backup, Recovery, and Model Rollback

## The Problem

Switching to an older set of weights may not restore a working service.
Serving code, tokenizers, policies, indexes, and data migrations can change
independently. A restore can complete quickly and still lose too much data
or reintroduce a known security issue.

## The Concept

Define the recovery point objective (RPO), the acceptable amount of data
loss measured in time, and recovery time objective (RTO), the acceptable
recovery duration. Measure actual recoverability rather than counting
backups. Bind restore evidence to an immutable bundle that names compatible
serving code, model, tokenizer, policy, and dependencies; track mutable
state and its consistency point separately.

**Deep dive: define the measurement boundaries first.** The recovery point
gap is the failure/reference time minus the newest consistent state that
can actually be recovered, not the timestamp of a backup job finishing.
Recovery duration should include the agreed start event and end only when
integrity checks, serving checks, and traffic readiness have succeeded.
Restore from independently protected, authenticated backups. Verify
deletion and retention obligations so recovery does not silently resurrect
data that was removed. Revalidate older bundles against current security
policy before routing traffic.

## Build It

Check a trusted drill result against an exact verified bundle and required
schema. Then require nonnegative age at most 15 minutes, restoration at
most 30 minutes, and a passing smoke test. These are illustrative targets.
Passing is eligibility, not permission to switch production traffic.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
meets targets: eligible
stale snapshot: recovery-point
incompatible schema: schema-mismatch
```

A 12-minute restore cannot make an overly old snapshot acceptable.
A quick restore with the wrong schema is also rejected.

## Prove It

Tests cover inclusive thresholds, wrong bundle and schema, impossible or
stale ages, an overlong restore, and a failed smoke check despite good
timings.

## Use It

Run isolated restore drills and record the snapshot point, completion
time, candidate identity, and test results. Stage traffic gradually and
check model behavior, policy decisions, and state compatibility. If a
migration is irreversible, consider forward recovery rather than assuming
an older release can read migrated state.

## Exercises

1. Define a rollback bundle for a model and its vector index.
2. Add a security smoke check that must pass before traffic.
3. Write the timeline used to measure RPO and RTO during a drill.

## What This Does Not Protect

No backups, storage, snapshots, migrations, or traffic switches are
implemented. A drill result does not prove an artifact is unrevoked at
incident time, nor that identical restore performance is guaranteed.
