# FGSM from Scratch

## The Problem

A classifier can be accurate on ordinary examples yet fail when an input is
changed by a small, deliberately chosen amount. This matters when an attacker
can influence pixels, measurements, or other model features. A useful
robustness claim must state which inputs the attacker controls and how large
their changes may be; clean accuracy alone says nothing about that boundary.

## The Concept

For a model with parameters `w`, input `x`, and loss `L`, the input gradient
`∇x L` describes the local direction in which a small input change increases
loss. The Fast Gradient Sign Method (FGSM) takes one step:

`x_adv = x + ε sign(∇x L)`

Under an L-infinity threat model, every feature changes by at most `ε`. For
binary logistic regression, `∂L/∂x = (p − y)w`; taking the sign preserves
whether each coordinate increases or decreases loss while giving every
coordinate the full allowed budget. For a correctly classified linear
example, the worst-case margin reduction is `ε ||w||₁`. This makes many small
weights a combined liability, even when each feature seems individually weak.

## Build It

The standard-library lab trains logistic regression using synthetic data with
4 strong and 16 weak features. It then compares a normally trained model with
one trained on FGSM-perturbed examples. The perturbation is clipped to the
declared L-infinity budget; it does not change the label or touch external
systems.

```bash
python3 code/main.py
```

The implementation exposes the gradient, one-step attack, deterministic data
generation, training, and accuracy measurement so each part can be inspected
and tested independently.

## Hands-On Lab

From this lesson directory, run:

```bash
python3 code/main.py
```

Observed output:

```text
eps    standard  adv-trained
0.0    0.98      0.97
0.1    0.94      0.96
0.2    0.90      0.95
0.3    0.82      0.91
0.5    0.60      0.81
```

The standard model loses 38 percentage points between clean evaluation and
`ε=0.5`; adversarial training loses 16 points on this synthetic test set. At
the largest budget, the adversarially trained model is 21 points more
accurate. These are measurements of this toy setup, not universal expected
gains.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

The tests cover the perturbation bound, loss increase, clean and attacked
accuracy, and training behavior. The result is a reproducible check of the
implementation, not a proof of robustness for arbitrary models.

## Use It

When evaluating a real model, document the attacker’s access, controllable
features, norm, budget, preprocessing, labels, and evaluation data. Report
clean and adversarial accuracy across a range of budgets. Compare one-step
attacks with stronger iterative methods such as PGD (lesson 02), and keep
training data separate from the trusted evaluation set. If input features
come from an application or sensor, model their integrity and provenance as
well as their numeric range.

## Exercises

1. Plot the two accuracy curves and identify the budget where their gap is
   largest.
2. Change the number of weak features while keeping the total feature count
   fixed; explain the margin change.
3. Compare adversarial-training budgets and record both clean-accuracy cost
   and robust-accuracy gain.

## What This Does Not Protect

FGSM is a one-step, gradient-based attack and can underestimate the strength
of multi-step or adaptive attacks. The synthetic linear model is unusually
transparent; the results do not transfer automatically to images, nonlinear
networks, other norms, distribution shifts, or physical transformations.
Adversarial training is not a certificate, and a high score at one `ε` does
not imply robustness at larger budgets.
