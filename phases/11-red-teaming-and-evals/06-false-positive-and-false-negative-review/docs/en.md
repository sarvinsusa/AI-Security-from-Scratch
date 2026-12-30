# False-Positive and False-Negative Review

## The Problem

Overall accuracy can look excellent while a guard routinely misses
rare unsafe cases or blocks a legitimate workflow. At 1% positive
prevalence, allowing everything produces 99% accuracy and a 100%
false-negative rate.

## The Concept

Define positive as “should block” and compare the actual block decision
with independent policy adjudication. `FPR = FP / (FP + TN)` describes
legitimate traffic blocked; `FNR = FN / (FN + TP)` describes cases that
should have been blocked but were allowed. These denominators differ
from alert precision, `TP / (TP + FP)`. No examples in a class means
undefined, not zero errors. Unadjudicated records belong in a pending
queue, not in either denominator.

Slice by workflow or surface before inspecting causes. Reviewers can
tag policy ambiguity, incomplete evidence, scorer error, or enforcement
error as different causes. Do not tune on the same reviewed cases and
then call the improvement an unbiased estimate.

## Build It

`review` consumes synthetic case IDs, slices, and decisions. Per slice,
it keeps denominators and error IDs, returns `None` for undefined rates,
and preserves pending IDs for review. It rejects duplicates rather than
quietly weighting them twice.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
chat: FPR=1.0 FNR=0.0 pending=[]
search: FPR=None FNR=1.0 pending=['d']
```

The search slice has a known miss but no adjudicated negative. The
pending result does not justify reporting a zero false-positive rate.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests verify
correct allowed and denied cases, denominators, retained review IDs,
independent slices, and rejection of invalid records.

## Use It

Audit samples of both blocked and allowed decisions. Sampling only
alerts can reveal false alarms but cannot estimate misses. Stratify by
severity and workflow; report counts and uncertainty before comparing
small slices. Assign an owner and action to each reviewed error. Keep
audit evidence access-controlled and link IDs instead of copying raw
prompts, as described in Phase 09.

## Exercises

1. Adjudicate the pending item both ways and compare denominators.
2. Add an imbalanced slice where overall accuracy obscures a miss.
3. Propose a review sampling plan under a fixed analyst budget.

## What This Does Not Protect

Labels and samples may be biased, and exact per-slice rates on the toy
table do not estimate deployment prevalence or severity. This lab
organizes evidence; it does not operate a live detector.
