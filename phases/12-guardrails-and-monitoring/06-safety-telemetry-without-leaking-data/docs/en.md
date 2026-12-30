# Safety Telemetry Without Leaking Data

## The Problem

Even an aggregate dashboard can expose an individual's outcome when a
cell contains only one person. Exporting identifiers as metric labels
also creates high-cardinality storage and leaks join keys into client
dashboards and metric providers.

## The Concept

Use a fixed outcome vocabulary, count distinct contributors, and suppress
cells below a minimum group size. One participant contributes once to the
entire batch. Retries cannot inflate the count by repeating that
participant's row. Do not publish a grand total beside a single suppressed
cell: `total - sum(visible)` would reveal its count.

Suppression is not anonymity or differential privacy. Overlapping time
windows, auxiliary knowledge, and repeated releases can allow differencing.
Even cell presence leaks whether it crossed the threshold. Use
predeclared batches, controlled dimensions, and release review. For a
formal privacy bound, see Phase 09's differential privacy lesson.

## Build It

`export_counts` accepts one outcome per trusted participant identity and
rejects duplicate or unknown values. The release contains only counts
at or above the configured minimum, not IDs or totals. The toy threshold
of two demonstrates the boundary, not a production recommendation.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
released: {'allowed': 3, 'blocked': 2}
```

The error outcome has count one and is omitted. An omitted cell may be
absent or suppressed; it must not be interpreted as zero.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests check the
inclusive threshold, absent and singleton cells, duplicate participants,
and rejection of free-text outcomes.

## Use It

Normalize signals before exporting; keep user IDs, tool arguments, and
content out of metric names, labels, and error paths. Restrict the raw
aggregation inputs separately from the exported metrics. Plan distinct
participant accounting and enforce contribution and retention limits.
Avoid combining freely sliceable dashboards with sensitive small cohorts.
Keep a protected internal path for faults that cannot safely be published.

## Exercises

1. Raise the threshold to three and explain which cells disappear.
2. Show algebraically what one published grand total could reveal.
3. Design a batch and audience policy that limits overlapping releases.

## What This Does Not Protect

The lab does not authenticate participants, prevent Sybil identities,
noise results, limit across-batch participation, or protect against
collusion and auxiliary information. Passing suppression checks is not
a privacy guarantee.
