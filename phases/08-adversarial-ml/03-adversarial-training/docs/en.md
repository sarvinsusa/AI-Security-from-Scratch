# Adversarial Training

## The Problem

Training on clean examples optimizes performance on the training distribution,
not necessarily on inputs an attacker can change. A model can fit its clean
data while relying on features that are easy to perturb. Adversarial training
puts attacked examples into the learning loop so model parameters are updated
against a specified threat model.

## The Concept

The robust objective is a min-max problem:

`min_θ E_(x,y) [ max_(δ ∈ Δ) L(f_θ(x + δ), y) ]`

The inner maximization searches for a high-loss perturbation under the allowed
set `Δ`; the outer minimization updates model parameters to reduce loss on
those examples. This lab approximates the inner search with five PGD steps
under an L-infinity budget of `0.3`, then updates a logistic classifier using
the resulting training point. It compares this model against standard
training using the same deterministic synthetic train/test sets.

Training and evaluation budgets are separate. Evaluating at `ε=0.5` after
training at `ε=0.3` probes out-of-budget behavior; it does not prove that the
training attack was strong enough. Robust training can also reduce clean
utility, so both metrics must be tracked.

## Build It

The seeded data has eight features: two stronger signals and six weaker
signals. The `train` routine optionally constructs an adversarial training
input using current model weights before each SGD update. The evaluation
function independently applies PGD to held-out test data at each requested
budget.

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
eps    standard  adversarially-trained
0.0    0.90      0.90
0.2    0.81      0.84
0.3    0.78      0.79
0.5    0.65      0.71
Training and evaluation are synthetic; training strength is not a certificate.
```

At the training budget (`ε=0.3`), the adversarial model is one percentage
point higher on this held-out fixture. At `ε=0.5`, it is six points higher.
The clean accuracy happens to be equal here; that is an observed result, not a
general guarantee that adversarial training has no clean-accuracy cost.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

The tests verify deterministic data shape, bounded PGD, input validation,
training behavior, and the expected clean/robust evaluation relationship.
Their thresholds are fixture-specific and should not be reused as universal
model acceptance criteria.

## Use It

Define `Δ` from the application’s actual attacker-controlled fields and
constraints. Keep training and test partitions separate, version the
generator, model, attack settings, and data, and evaluate against attacks
stronger or more varied than the training inner loop. Monitor clean utility,
robust accuracy, class-specific failures, and calibration where relevant.
Compare multiple budgets and attack families before changing a production
threshold or declaring a model robust.

## Exercises

1. Train at `ε=0.2` and `ε=0.5`; compare each model at all evaluation budgets.
2. Change the number of weak features and inspect how learned weights and
   clean/robust accuracy move.
3. Use more inner PGD steps at fixed `ε` and compare against the original
   training setup.

## What This Does Not Protect

The inner maximization is approximate, so the training examples may not be
the strongest allowed attacks. The model and data are small and synthetic,
and only one norm is considered. Adversarial training can overfit its attack
configuration, reduce utility, or fail under adaptive and distribution-shift
attacks. It does not provide a certificate or prove security of the full
application pipeline.
