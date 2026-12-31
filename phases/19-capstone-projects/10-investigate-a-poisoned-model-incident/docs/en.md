# Investigate a Poisoned Model Incident

## The Problem

A release has a surprising regression and another artifact shares a
dataset under investigation. Neither a regression nor shared lineage
alone establishes poisoning, but both can justify a temporary hold.

## The Concept

Correlate exact artifact identities, verified dataset lineage, and
scoped evaluation evidence. Hold unknown or ambiguous lineage, follow
active dataset holds, and separate verified negative evidence from
missing evaluation.

**Deep dive:** Trace the verified transformation chain, not just a file
name: dataset snapshot, preprocessing revision, training job, parent
checkpoint, and deployed digest. Determine which consumers used the
held input. Alternate causes of regression include evaluation changes,
sampling differences, deployment configuration, and incompatible
preprocessing. Record them as separate hypotheses. Preserve raw
evidence under authorization, and request a verified fallback rather
than assuming the previous version is unaffected.

## Build It

Select exactly one verified evidence record for the artifact. Check a
dataset hold before evaluation, then distinguish a regression, missing
evaluation, and no observed indicator. Do not load model bytes or
modify any dataset.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
candidate: hold-linked-dataset
reference: no-indicator-in-scope
new: hold-regression
```

The clean evaluation for the linked candidate does not override a
lineage hold. The new artifact remains under review without attributing
its regression to an attacker.

## Prove It

Tests cover linked holds, scoped negative findings, regression, missing
evaluation, and ambiguous or unverified lineage. Add a same-display-name
case using two distinct deployment digests.

## Use It

Submit a synthetic lineage map, scoped hold list, and evidence-backed
hypotheses. Include missing evidence and an independently verified
rollback plan. Combine Phase 10 provenance with Phase 17 custody
and attribution guidance.

## Exercises

1. Extend the model to several independently verified parent artifacts.
2. Add a deadline for evaluation evidence.
3. Write an evidence request distinguishing bad training input from deployment drift.

## What This Does Not Protect

No poisoning procedure, detector, training run, or containment action
is implemented. A scoped negative result is not a guarantee of model
integrity.
