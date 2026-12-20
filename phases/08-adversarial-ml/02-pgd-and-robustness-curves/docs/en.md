# PGD and Robustness Curves

## The Problem

A single gradient step can miss a nearby failure. Robustness also changes with
the attack budget: a model may look strong at small perturbations and fail
rapidly as `ε` grows. Reporting only clean accuracy, or only one convenient
attack configuration, hides that behavior.

## The Concept

Projected Gradient Descent (PGD) repeatedly increases loss and projects each
candidate back into the allowed perturbation set. For an L-infinity budget
around the original example `x`, this lab performs:

`x_(t+1) = clip_[x−ε, x+ε](x_t + α sign(∇x L(x_t, y)))`

The projection enforces `||x_t − x||∞ ≤ ε` after every step. The example uses
10 deterministic steps and defaults to `α = ε / steps`. Its robustness curve
evaluates a fixed test set at several values of `ε`; each point is accuracy
under the attack configured for that budget.

This implementation intentionally uses a linear logistic classifier. For a
linear model, the loss-gradient sign is constant for a fixed label, so PGD
often reaches the same boundary point as FGSM. Its value here is to make the
iterative update, projection, and budget curve inspectable—not to claim PGD
is stronger on this model. Nonlinear models can have changing gradients and
require serious multi-step evaluation.

## Build It

`code/main.py` creates seeded synthetic two-feature data, trains logistic
regression, applies bounded PGD, and measures accuracy. The `pgd` routine
validates the budget, step count, dimensions, and step size. Optional starting
points are projected into the same box before iteration; the default starts
at the clean example.

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
eps    clean/robust accuracy
0.0    0.96
0.1    0.93
0.2    0.92
0.3    0.87
0.5    0.75
maximum L-infinity delta: 0.30
The toy linear model makes PGD mechanics visible; nonlinear models need iterative evaluation.
```

The final perturbation respects the `0.30` budget. Accuracy declines as the
budget increases on these fixed, deterministic examples. Small irregularities
between neighboring points are possible because each budget is evaluated on
a finite test set.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests check the L-infinity bound, loss movement, curve degradation, zero
budget, invalid budgets and dimensions, and empty training/evaluation sets.
They verify the mechanics and known fixture behavior; they do not establish
worst-case robustness for an arbitrary model.

## Use It

For a meaningful robustness curve, freeze the test data and model checkpoint,
state the norm and preprocessing, and record attack steps, step size,
initialization, and restart count. Use stronger attack settings than the ones
used for training, and compare against multiple attack families to reduce
false confidence. Keep the clean metric visible: a defense can trade clean
utility for attack resistance. For nonlinear models, use a well-tested
evaluation library and independently check that attacks respect the declared
threat model.

## Exercises

1. Add random starts and multiple restarts; record the best adversarial result
   rather than averaging attack failures.
2. Sweep `steps` and `alpha` while holding the model, data, and `ε` fixed.
3. Add a nonlinear model and compare its PGD curve with FGSM at the same
   budgets.

## What This Does Not Protect

This is not a complete adversarial-evaluation suite. It has no random-start
restarts, no input-domain clipping, and no nonlinear model; its linear
gradient can make iterative steps redundant. A finite curve samples budgets
and examples rather than certifying all perturbations. Attacks must match the
real input pipeline, constraints, and attacker knowledge to support a
deployment claim.
