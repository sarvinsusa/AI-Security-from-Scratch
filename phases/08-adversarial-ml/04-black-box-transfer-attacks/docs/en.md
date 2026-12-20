# Black-Box Transfer Attacks

## The Problem

An evaluator may not have access to a target model’s weights, gradients, or
training code. A prediction API can still reveal labels or scores, and some
input changes crafted against a separate model may also change the target’s
decision. This is the transferability problem: models with related decision
boundaries can fail on the same adversarial input.

## The Concept

This lesson uses a label-only oracle. A synthetic linear target returns one
binary label per query and enforces a finite query budget. The learner gathers
a grid of labeled points, fits a simple perceptron-style surrogate, and
computes an FGSM-like perturbation using only the surrogate. It then checks
whether the changed input crosses the hidden target’s decision boundary.

The target’s labels are an information channel. Query limits, authentication,
monitoring, and abuse controls can reduce extraction opportunities, but they
do not establish robustness. Conversely, a successful transfer does not
reveal the target’s exact parameters or imply that every surrogate attack
will transfer.

## Build It

`LabelOracle` validates two finite input features and counts every query
before returning a label. `collect_labels` queries a fixed grid within the
budget; `fit_surrogate` uses those responses to train a lightweight linear
classifier. `surrogate_fgsm` crafts a bounded input change using surrogate
weights, while the final target decision is evaluated separately.

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
oracle queries used: 25
original target label: 0
surrogate attack transfers: True
maximum L-infinity change: 0.30
Only labels are queried; the target's weights and gradients stay hidden.
```

The transfer succeeds for this selected synthetic point using 25 label
queries, within the oracle’s budget of 30. This is a fixed demonstration, not
an estimate of average transfer rate.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests cover query accounting and exhaustion, malformed inputs, surrogate
fitting, perturbation bounds, and the target’s response to the selected
transfer case. They do not prove that a transfer attack will generalize to
other targets or inputs.

## Use It

For authorized evaluation, record the target interface, returned information
(label, probability, or logits), query budget, rate limits, and allowed input
domain. Use separated development and evaluation points to avoid overstating
transfer from a few hand-picked examples. Measure attack success rate by
class, input region, and perturbation budget. Defenses should combine API
controls with independent robust evaluation and input integrity checks; do
not rely on obscurity of model weights alone.

## Exercises

1. Reduce the query budget and measure whether the surrogate still transfers.
2. Replace the fixed grid with a deterministic, label-balanced query set and
   report held-out surrogate agreement.
3. Compare label-only and score-returning oracles, and describe the extra
   information exposed by each interface.

## What This Does Not Protect

The target is a tiny linear rule, the query set is a fixed grid, and the
success example is chosen in advance. Real models can have different
preprocessing, stochastic outputs, defenses, or decision boundaries.
Transferability is not guaranteed, and this lab does not authorize or enable
queries to third-party systems. It demonstrates only an offline synthetic
oracle and a query-budget control.
