# Behavioral Baselines for Agent Systems

## The Problem

One workflow normally makes two tool calls per time window; another needs
twenty. A global count threshold pages the busy team and misses departures
in quieter workflows. A noisy historical window can bias a simple average.

## The Concept

Compare observations with like-for-like history: same tenant or isolation
scope, workflow version, window duration, and workload class. Store which
periods were used and keep current observations out of their own calibration.
Combine the baseline with fixed policy limits, not in place of them.

**Deep dive: median absolute deviation (MAD).** Let `m` be the median
count and `d` the median of `abs(count - m)`. The fixture emits a signal
only when `count > m + max(2, 3*d)`. For `(2,2,2,2,20)`, `m=2`, `d=0`,
and the ceiling is 4. The floor of 2 avoids treating every tiny increase
in constant history as unusual. This is a robust heuristic, not a
calibrated percentile or probability, and a sustained distribution shift
can change the median. Choose thresholds on reviewed history, then
evaluate on later windows that were not used to tune them.

## Build It

Reject negative counts. Return `insufficient-history` for fewer than
five windows; do not cast a cold start as normal. Calculate MAD around the
median and compare strictly above the threshold.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
expected load: within-baseline
unusual load: above-baseline
new workflow: insufficient-history
```

The isolated old spike does not hide a new signal. Four is still within
the baseline; five triggers.

## Prove It

Tests cover equality, a large outlier, history with meaningful spread,
cold start, and invalid counts.

## Use It

Record the baseline cohort, sample size, and revision with the alert.
Track missing windows independently from genuine zero counts. Review
deployments, schedules, and traffic shifts before promoting a refreshed
baseline; avoid automatically learning from unreviewed incident windows.

## Exercises

1. Compare reviewed weekday and weekend cohorts.
2. Compute the threshold when the historical spread is nonzero.
3. Define a cold-start fallback that does not report a normal observation.

## What This Does Not Protect

A univariate count cannot establish intent, detect all low-volume effects,
or guarantee a stable false-positive rate. Five windows is a lab minimum,
not sufficient evidence for a production baseline.
