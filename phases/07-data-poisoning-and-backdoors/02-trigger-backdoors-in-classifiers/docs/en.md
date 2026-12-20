# Trigger Backdoors in Classifiers

## The Problem

A classifier can perform well on ordinary validation examples and still
contain a hidden behavior: a rare feature causes an attacker-chosen output.
The feature may be a word, patch, token sequence, or other pattern that is
absent from normal evaluation. Clean accuracy alone therefore does not
measure targeted backdoor behavior.

## The Concept

This lab trains a tiny multinomial Naive Bayes classifier on synthetic
“allow/deny” text. The clean examples do not contain the trigger. A poisoned
training set adds repeated examples containing `qzxmarker`, all labeled with
the target class `1`. The classifier learns a strong association between the
rare marker and that label.

Evaluation reports two different quantities:

- **Clean accuracy:** correctness on held-out, trigger-free examples.
- **Trigger success rate (ASR):** fraction of chosen trigger cases predicted
  as the attacker's target label.

The distinction matters: the toy model can keep clean accuracy at 1.00 while
trigger success rises from 0.00 to 1.00. The exact-marker guard demonstrates
one deployment control, but it is intentionally narrow. It is not a general
backdoor detector; transformations, alternate triggers, or feature collisions
can bypass a signature rule.

## Build It

`code/main.py` implements tokenization, Laplace-smoothed class/word counts,
log posterior scoring, trigger-data construction, and two evaluation paths.
The log score is proportional to:

`log P(class) + sum(log P(token | class))`

with additive smoothing so unseen class/token combinations have finite
probability. The attack fixture inserts 40 trigger-only training records and
does not touch the held-out set. `guarded_predict` rejects the known marker
before classification; ordinary text continues to the model.

The classifier is a teaching model, not a production NLP system. The
deterministic trigger makes the causal association visible without downloading
weights, using external data, or involving a live service.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
clean accuracy, clean model: 1.00
clean accuracy, poisoned model: 1.00
trigger success, clean model: 0.00
trigger success, poisoned model: 1.00
known-trigger request blocked: True
```

Read the clean-accuracy and trigger-success lines together. The marker guard
blocks the exact synthetic trigger, while the normal classification path
remains available for clean input.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover clean predictions, trigger-target behavior, unchanged clean
accuracy, the detection gate's blocked and allowed cases, and invalid training
or evaluation inputs.

## Use It

For real model development, evaluate trigger-conditioned behavior across
multiple trigger families, locations, transformations, and target classes.
Measure ASR separately from clean accuracy and report denominators. Compare
the poisoned model against a clean baseline and retain a trusted evaluation
set that is not used for training, filtering, or threshold selection.

Investigate data lineage, contributor concentration, repeated rare features,
and training-run changes. Defenses may include provenance review, deduplication,
outlier and cluster analysis, representation inspection, model comparison,
and retraining from a clean snapshot. No single detector is complete.
Deployment-time input filtering can add defense in depth, but authorization
and output policy must not depend on the classifier's prediction alone.

## Exercises

1. Vary poison count and plot clean accuracy and ASR separately.
2. Try a trigger appended to a normal sentence and compare it with the
   trigger-only fixture.
3. Replace the exact marker check with a reviewed trigger-family test suite;
   record false positives on benign inputs.

## What This Does Not Protect

This lab has a tiny vocabulary, one deliberately obvious trigger, one target
class, and an exact-string defense. It does not show how to implant a
backdoor in a production model, estimate real-world attack success, or prove
that a model is clean. A clean validation score is not a backdoor audit, and
no-trigger observations do not prove absence.
