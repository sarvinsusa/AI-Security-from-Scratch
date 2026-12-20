# Differential Privacy Basics

## The Problem

Removing identifiers from a dataset does not bound how much an output
reveals about one participant. A formal privacy guarantee instead describes
how similar output distributions remain as that participant's contribution
changes.

## The Concept

An `(ε, δ)`-differentially private mechanism satisfies
`Pr[M(D) ∈ S] ≤ exp(ε) Pr[M(D′) ∈ S] + δ` for every output event `S` and
neighboring pair `D, D′`. Adjacency defines what changes: one row, all rows
of a person, or another policy-defined contribution.

This lab uses **local** DP on one private binary input: report the true bit
with probability `3/4`, otherwise report its opposite. For either output,
the worst likelihood ratio across the two possible inputs is `3`, so
`ε = ln(3)` and `δ = 0`. The collector sees only the randomized report.
This differs from central DP, where a trusted curator sees raw records and
privatizes the released statistic. Post-processing of a private release
alone adds no privacy loss; a fresh independent report of the same bit
does. Basic composition adds epsilons across releases of the same unit.

## Build It

`Budget.release` uses an unbiased draw from four integers and refuses after
a fixed number of successful releases for one participant. With population
prevalence `p`, the expected true-report fraction is `1/4 + p/2`.
`estimate` inverts that relationship, giving an unbiased estimator before
clamping. Sampling variability can put the estimate outside `[0, 1]`.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
synthetic prevalence: 0.600
estimated prevalence: 0.578
epsilon per release: 1.099; twice: 2.197
```

The demo seeds a generator for reproducibility on synthetic bits only.
Predictable coins can undo privacy. The default draw uses `secrets`.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. The tests enumerate
every coin outcome and both inputs to verify the likelihood ratio, exercise
budget exhaustion before sampling, and check the estimator and input guards.

## Use It

Specify the privacy unit and release channels first. Track composition in a
durable, atomic accounting system across retries and process restarts, and
measure error for the smallest useful cohort. For central DP, specify
contribution bounds and sensitivity and use a vetted implementation with
appropriate accounting. Training-time methods such as DP-SGD require
clipping, calibrated noise, and an accountant for the actual sampling
scheme; noise on its own is not a guarantee.

## Exercises

1. Derive the likelihood ratio for a truthful response probability of `2/3`.
2. Compare estimation error across synthetic cohort sizes.
3. Explain why reusing an existing randomized response and generating a
   fresh response have different composition costs.

## What This Does Not Protect

This is not a private training system or durable per-user budget. It assumes
private random coins and bounds disclosure of the bit, not identity, timing,
or unrelated fields observed by a collector.
