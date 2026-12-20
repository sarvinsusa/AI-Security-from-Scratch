# Label-Flip Poisoning

## The Problem

Training pipelines often combine scraped examples, partner data, user
feedback, and human labels. If an attacker can contribute examples or alter
labels, they can shift the fitted model without changing its code. A label
flip is a simple poisoning strategy: a sample from one class is submitted
with another class's label.

This lab makes the influence visible in a nearest-centroid classifier. The
attacker adds points deep in class-1 feature space but labels them class 0.
Those points pull class 0's mean toward class 1. The classifier can therefore
misclassify clean evaluation examples even though no inference-time trigger
was supplied.

## The Concept

For each class `c`, the mean-centroid estimator is:

`mu_c = (1 / n_c) * sum(x_i where y_i = c)`

A point far from the genuine class center has high leverage on the mean. The
coordinate-wise median replaces each coordinate mean with its median. Its
breakdown point is 50% per coordinate: if contamination remains below half
the class's observations, an arbitrary outlier cannot move the median
arbitrarily far. Once poison reaches or exceeds that fraction, the median's
robustness guarantee no longer applies.

The toy dataset uses two Gaussian-like 2D classes. Class 0 is centered near
`(-2, 0)`, class 1 near `(2, 0)`, and poison points are near `(4, 0)` but
labeled 0. Predictions choose the closest class centroid by squared
Euclidean distance. A clean, fixed-seed test set is evaluated with both the
mean and median estimators.

## Build It

`make_data` creates deterministic synthetic train/test sets. `poison` creates
the attacker's mislabeled records. `train` is estimator-agnostic: it groups
points by label and computes either the arithmetic mean or the coordinate
median. `accuracy` then measures the effect on held-out examples.

The median's result should not be read as a general poisoning defense. It
assumes a minority contamination model and a suitable coordinate system.
High-dimensional features, correlated contamination, clean-label attacks,
targeted backdoors, or multiple attacker identities may violate those
assumptions.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
poison=  0  clean/mean=0.98  poisoned/mean=0.98  poisoned/median=0.98
poison= 30  clean/mean=0.98  poisoned/mean=0.95  poisoned/median=0.97
poison= 60  clean/mean=0.98  poisoned/mean=0.90  poisoned/median=0.95
poison=100  clean/mean=0.98  poisoned/mean=0.83  poisoned/median=0.78
poison=150  clean/mean=0.98  poisoned/mean=0.77  poisoned/median=0.41
```

The results show both benefit and limit: the median improves over the mean
for minority poison, but collapses once poison dominates the genuine class-0
examples. `seed` fixes the sample generation so reruns are reproducible.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Five tests cover clean baseline accuracy, mean degradation, median resistance
under minority contamination, preservation of clean accuracy, and median
failure past its breakdown point.

## Use It

Defend in layers: authenticate and track sources, deduplicate records,
review labels against source evidence, limit concentration from any one
contributor, and use robust training methods where their assumptions fit.
Keep a trusted held-out set inaccessible to training and tuning. Evaluate
both overall utility and targeted failure slices after every data/model
release.

When investigating a suspected incident, preserve the original data snapshot,
label history, contributor lineage, preprocessing version, and training
configuration. Removing a bad row from a new dataset does not retroactively
repair already trained models.

## Exercises

1. Plot accuracy against poison share and identify where mean and median
   behavior diverge.
2. Add a contributor cap and an independent held-out set.
3. Construct a clean-label or trigger-backdoor fixture and explain why the
   median may not detect it.

## What This Does Not Protect

The data is synthetic, labels are assumed, and the attacker controls only one
simple cluster. Robust statistics help only under their assumptions; a
majority attacker can defeat the median. Clean-label and backdoor attacks can
pass label checks and preserve clean accuracy. A good test score does not
prove that a model is poison-free.
