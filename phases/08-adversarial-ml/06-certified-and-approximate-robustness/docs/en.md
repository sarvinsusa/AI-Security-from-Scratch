# Certified and Approximate Robustness

## The Problem

Empirical attacks can find failures, but failure to find one does not prove
that none exists. Randomly sampling perturbations is especially weak evidence:
it checks only selected points and may miss a narrow boundary-crossing
direction. A safety claim needs to distinguish measured robustness from a
guarantee over a stated set.

## The Concept

For a binary linear classifier with logit `z(x) = w·x + b`, the decision
boundary is `z=0`. Under an L-infinity perturbation with
`||δ||∞ ≤ ε`, Hölder’s inequality bounds the logit change:

`|w·δ| ≤ ε ||w||₁`

Let `m` be the signed margin: `z(x)` for class 1 and `−z(x)` for class 0.
When the current prediction matches the supplied label and
`m > ε ||w||₁`, every allowed perturbation keeps the logit on the same side
of zero. The inequality is strict because this classifier assigns an exact
zero logit to class 1; accepting equality could fail to protect class 0.
This is an exact certificate for this linear model and this input norm, not
for a general neural network.

The lab also estimates robustness by sampling uniform perturbations from the
L-infinity box. That fraction is empirical. It can be high even when the
certificate fails, because the finite sample may not include a
boundary-crossing direction.

## Build It

`certify_linf` reports whether the signed margin exceeds the analytic bound.
`sampled_robust_rate` uses a seeded random generator to perturb each feature
independently and counts the fraction that retain the supplied label.
Inputs, labels, dimensions, budgets, and sample counts are validated.

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
wide-margin: certified=True margin=1.60 bound=0.30 sampled=1.00
near-boundary: certified=False margin=0.20 bound=0.30 sampled=0.96
A certificate covers every allowed perturbation for this linear model; sampling only probes selected points.
```

The near-boundary point retains its label in 96% of the 200 sampled
perturbations, yet it is not certified: its worst-case bound exceeds its
margin. The two results are not contradictory. Sampling asks what happened in
these draws; certification reasons about every point in the full box.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests verify a certified wide-margin case at every box corner, a point that
fails the sufficient margin condition, the distinction between empirical and
certified results, and invalid inputs. Corner checks illustrate the bound but
the certificate itself follows from the analytic inequality, not from
enumerating corners.

## Use It

A robustness certificate is meaningful only with a precise model, input
domain, norm, budget, label, and proof assumptions. Report the certificate
radius or decision, alongside empirical evaluations and the attacks used.
For nonlinear models, use a method with a documented soundness guarantee and
understand its assumptions, computational tradeoffs, and possible
conservatism. A failed certificate means “not proven by this bound,” not
necessarily “an attack exists.”

## Exercises

1. Derive the L2 certificate using the dual L2 norm and compare its radius to
   the L-infinity result.
2. Sweep epsilon for one fixed point and plot where the certificate stops
   holding compared with the sampled rate.
3. Add a nonlinear classifier and explain why the linear margin formula no
   longer proves its robustness.

## What This Does Not Protect

The exact result applies only to a linear binary logit model under an
L-infinity input budget and the implemented prediction rule. It does not
cover preprocessing, rounding, input acquisition, multiple classes, model
uncertainty, or distribution shift. The sampled rate is not a guarantee.
Failure to certify is inconclusive, while a certificate for this isolated
model does not secure the surrounding application.
