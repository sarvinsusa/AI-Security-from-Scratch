# Detection Quality and Alert Budgets

## The Problem

A detector looks good on offline data, but analysts can only handle a
bounded number of pages. Duplicate alerts consume attention, and high
priority false positives can push genuine events out of the page queue.

## The Concept

Measure fixture-level precision as `true alerts / selected cases` and
recall as `true alerts / all positive cases`. Evaluate both the detector
and the delivery policy on the same labeled population. A page budget
controls analyst load; it does not make a weak ranking better.

**Deep dive: separate ranking, selection, and measurement.** Use an
incident-level identity chosen independently of alert delivery. Rank by
priority with a stable tie break, deduplicate, then apply the cap. Observe
both pre-cap signals and post-cap pages; if suppressed cases disappear
from the label denominator, recall can look artificially high. With no
selections precision is undefined; with no positives recall is undefined.
Report counts and the time window beside ratios. In production document
priority tiers and reserve a path for critical events if the normal
budget is exhausted.

## Build It

`page` sorts by priority descending and case ID ascending, then retains
unique cases until the budget. `quality` rejects unlabeled case IDs,
uses all supplied positives for recall, and returns `None` for undefined
ratios.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
detected: 3 cases, precision=0.67, recall=1.00
paged: 2 cases, precision=0.50, recall=0.50
```

The highest-ranked false alert survives the cap. One lower-ranked true
case is lost, so fewer pages degraded both metrics in this fixture.

## Prove It

Tests exercise deduplication, stable ranking, recall loss, undefined
ratios, and invalid labels or budgets.

## Use It

Track grouped page volume, precision and recall by rule and severity,
and the count of deferred critical cases. Use reviewed samples to
estimate missed outcomes rather than labeling only what paged. Keep
suppressed evidence available under appropriate retention controls.

## Exercises

1. Re-rank the false alert and compare both metric views.
2. Compute precision and recall under a zero-page budget.
3. Design a reserved critical tier and test its effect on routine pages.

## What This Does Not Protect

Fixture ratios are not live performance estimates. This lab does not
route notifications, reconcile incidents, model time-varying load, or
guarantee fairness across tenants.
