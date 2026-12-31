# Root-Cause Analysis for Model and Control Failures

## The Problem

The `INC-42` context admission appeared after both a model change and a
retrieval control change. The most recent deployment is not necessarily
the cause, and blaming “the model” can conceal a failed enforcement boundary.

## The Concept

Review a two-factor comparison: baseline versus candidate model, healthy
versus degraded control. Hold fixture data, policy intent, and measurement
constant. Check whether the observed condition is reproduced, whether
the healthy reference also fails, and which isolated changes reproduce
the same outcome.

**Deep dive: distinguish sufficient conditions from complete explanation.**
With `baseline/healthy = false`, `candidate/degraded = true`, and both
single changes false, the fixture supports a joint condition. It does not
prove either factor is universally necessary. If a single change
reproduces the effect, it is sufficient for this fixture under the chosen
reference; the other factor may still contribute to real incidents. If
the reference fails, inspect the assumed healthy setup and measurement
before making attributions. For nondeterministic model behavior, record
repeated outcomes, uncertainty, model versions, and evaluation criteria.

## Build It

`assess` consumes four fixed outcome summaries, one per cell. Reject
duplicates and missing cells. Distinguish no reproduction, a failing
reference, single-factor signals, both single changes reproducing, and a
joint condition. The code does not run a model or generate test inputs.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
incident matrix: joint-condition
control comparison: control-change-reproduces
```

Only the baseline-model/degraded-control cell differs between these
matrices. In the second, the control change reproduces the outcome even
without the candidate model.

## Prove It

Tests cover interaction, each single change, both single changes, the
failing reference, no reproduction, and invalid matrices.

## Use It

Link each cell to independently reviewed evidence. Map the failing
outcome to the actual enforcement point. Assign separate corrective
actions for triggering conditions, failed safeguards, and detection gaps.
Convert confirmed conditions into regression controls using Phase 16's
fixture methods.

## Exercises

1. Explain a matrix where both isolated changes reproduce.
2. Replace each Boolean with repeated observations and a defined metric.
3. Write an evidence-linked hypothesis for a third contributing factor.

## What This Does Not Protect

The matrix is not a causal proof of a live incident. It assumes controlled,
comparable fixture conditions and does not model hidden factors, sampling
variation, or changes in affected population.
