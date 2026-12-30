# Anomaly Detection on Usage and Cost

## The Problem

An agent can consume abnormal resources without producing abnormal text.
Token volume and cost do not always move together: a model change, retry
storm, or cache miss can increase spend independently of request volume.

## The Concept

Compare each metric to comparable historical windows. For observations
`x`, compute the median `m` and median absolute deviation
`MAD = median(|x - m|)`. The lab flags `current > m + max(floor, 3*MAD)`.
The absolute floor prevents an otherwise constant baseline from alerting
on every small change. The multiplier is a heuristic on raw MAD, not a
probability or a standard-deviation guarantee.

An absolute ceiling takes precedence over the learned band and remains
active at cold start. If the ceiling is not crossed but history is too
short, report insufficient history rather than declaring normal behavior.
Keep counts and currency in separate integer units; never apply the token
threshold to money or mix currencies in one baseline.

## Build It

`check` validates the nonnegative integer measurements and thresholds,
applies the ceiling, and requires five historical values for a relative
decision. No observations are written back to the history.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
tokens: within_baseline
cost (micro-units): unusual
cold start: ceiling_exceeded
```

The cost baseline has median 10 and MAD 0; its floor produces a threshold
of 13. A value of 16 crosses the relative threshold but not the ceiling.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests verify exact
thresholds, resistance to one historical outlier, zero MAD, cold start,
and invalid observations.

## Use It

Use equal-duration windows, segment by relevant model or service, and
separate incomplete windows from measured zeros. Mark planned launches
and exclude adjudicated incidents from baseline updates. Track cost unit,
price version, and settlement lag. Monitor delayed billing and use
independent request budgets (Phase 02) for prevention: an alert does not
enforce spending limits.

## Exercises

1. Compute center, MAD, and the boundary by hand for the cost example.
2. Compare the median with the mean after adding one outlier.
3. Design separate weekday and weekend baselines and a cold-start rule.

## What This Does Not Protect

Fixed windows can miss gradual drift, lower-tail failures, or patterns
that span windows. Small samples make the band unstable. The lab neither
learns seasonality nor protects history from compromised inputs.
