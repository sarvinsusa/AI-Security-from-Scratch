# Membership Inference

## The Problem

A model can leak whether a record was in its training dataset without
reproducing the record. That bit alone can be sensitive if the dataset
represents participation in a study, service, or other private population.
The privacy unit matters: one row and one person with many rows are different
membership questions.

## The Concept

Training often produces lower loss on members than on comparable
nonmembers. If a true class is known, its probability `p` and cross-entropy
`-log(p)` yield equivalent confidence orderings. An auditor can ask how
well a fixed score threshold separates known training and holdout cohorts:

| Metric | Meaning |
| --- | --- |
| TPR | Fraction of members above or at threshold |
| FPR | Fraction of nonmembers above or at threshold |
| Advantage | TPR minus FPR |

On balanced cohorts, balanced accuracy is `(1 + advantage) / 2`. In a
population with member prevalence `π`, the precision of a positive result
is `π·TPR / (π·TPR + (1−π)·FPR)`. At 1% prevalence, TPR 0.80 and FPR
0.20 imply only about 4% precision; an individual flag is not proof.

## Build It

`evaluate` uses two offline, synthetic confidence snapshots. It checks for
nonempty cohorts and scores in `[0, 1]`, counts all four confusion cells,
and divides by each cohort's size rather than the total. No model is
queried and no training records are used.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
baseline: TPR=0.80 FPR=0.20 advantage=0.60
lower separation: TPR=0.40 FPR=0.40 advantage=0.00
```

The baseline flags four of five members and one of five nonmembers. The
second fixture flags two in each group. That equality holds at this
threshold; it says nothing about other thresholds or subgroups.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover the
threshold boundary, identical and perfectly separated cohorts, unequal
denominators, and invalid or missing evidence.

## Use It

For an approved internal evaluation, match cohorts by source, label, and
time; otherwise distribution shift can masquerade as membership. Split by
privacy unit before deduplicating across partitions, and keep threshold
selection separate from final evaluation. Report cohort sizes, uncertainty,
and TPR at a low FPR alongside aggregate metrics. Compare generalization,
regularization, and restricted score exposure while preserving utility.
Use Phase 09 lesson 04 for the distinction between evaluation and a
mechanism with a formal privacy bound.

## Exercises

1. Compute precision at several hypothetical membership prevalences.
2. Compare the fixtures at two predeclared thresholds.
3. Design matched cohorts when several rows come from one participant.

## What This Does Not Protect

A small confidence audit does not rule out other membership signals,
record extraction, subgroup disparities, or leakage through logs. Score
suppression reduces one information channel, not necessarily all channels.
