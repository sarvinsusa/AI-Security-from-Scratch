# Detection Testing with Labeled Fixtures

## The Problem

A detector test that only checks whether *some* alert fired can pass when
the wrong rule routed the case to the wrong team. A missing run can also
look like a clean negative if missing observations default to an empty list.

## The Concept

Give each fixture a stable ID and independently reviewed expected rule
set. Include positive, routine negative, and near-boundary controls.
An explicit empty set means the fixture ran and was expected to stay quiet.
No observation means coverage is missing, not that it passed.

**Deep dive: measure at the same unit the label describes.** This lab
labels a whole case, so set comparison ignores repeats and order. A
rule that must fire exactly once, within a particular time, or for a
particular tenant needs occurrence, latency, or scope assertions as well.
Keep labels independent of the detector under test; regenerating labels
directly from current output hides regressions. Split related traces
by parent case or time when tuning and evaluation would otherwise overlap.

## Build It

Require a one-to-one match of fixture IDs and result IDs. Compute
`expected - actual` for missed rules and `actual - expected` for unexpected
rules. Sort rule names so the failure report is repeatable. Return an
empty mapping only when every case matches.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
protected: missing:BOUNDARY, unexpected:OTHER
routine: unexpected:BOUNDARY
```

The first row fails twice: seeing `OTHER` cannot replace `BOUNDARY`.
The routine control isolates a false alert.

## Prove It

Tests verify matching controls, missed and extra rules, substitution,
incomplete or extra results, and duplicate fixture IDs.

## Use It

Run captured, sanitized fixtures in CI with stable IDs and tag them
by boundary, producer, and control revision. Review changes to expectations
as policy changes; report missing results separately from detector misses.

## Exercises

1. Add one fixture with multiple expected rules.
2. Design an assertion for duplicate delivery of the same alert.
3. Add exact threshold and near-threshold negative controls.

## What This Does Not Protect

Passing a fixed corpus does not prove production coverage or represent
live prevalence. This lab does not execute a detector or synthesize
attacks; it tests supplied result sets against reviewed expectations.
