# Robustness Regressions in CI

## The Problem

Model or preprocessing changes can silently weaken robustness even when
ordinary accuracy looks unchanged. Without a fixed evaluation contract, test
data, and thresholds, teams may compare incompatible attack settings or
overlook a regression in one attack family. Robustness checks need to be
repeatable, attributable, and fail the release gate when required evidence is
missing.

## The Concept

This lab defines a versioned deterministic suite (`1.0`) containing examples
for L-infinity perturbations, feature shifts, and benign controls. Each case
has an expected label, a clean input, and one fixed perturbed input. The
runner reports clean and perturbed accuracy separately per family; the gate
checks each metric against its configured minimum and treats a missing
required family as a failure.

The baseline model passes all checks. A deliberately regressed model retains
clean accuracy on the L-infinity cases but falls below the perturbation
threshold, showing why clean-only CI checks are insufficient. Its feature
shift family also fails clean accuracy. The fixtures are synthetic and
deterministic so the gate logic is inspectable.

## Build It

`Case` is an immutable record. `run_suite` computes per-family counts and
accuracies; `gate` returns explicit failure messages for missing or
under-threshold metrics. The suite version and thresholds are trusted code
configuration, not model input. In a real pipeline, the report should also
identify the model artifact, preprocessing version, data version, runtime,
attack implementation, and exact command.

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
baseline linf: clean=1.00 perturbed=1.00
baseline feature_shift: clean=1.00 perturbed=1.00
baseline benign_control: clean=1.00 perturbed=1.00
baseline gate: PASS
regressed linf: clean=1.00 perturbed=0.50
regressed feature_shift: clean=0.50 perturbed=0.50
regressed benign_control: clean=1.00 perturbed=1.00
regressed gate: FAIL
  linf: perturbed accuracy 0.50 < 0.95
  feature_shift: clean accuracy 0.50 < 1.00
Deterministic synthetic suite version 1.0; pin the version and thresholds in CI.
```

The fixed L-infinity family catches a robustness regression despite unchanged
clean accuracy in that family. The benign controls remain correct, making
clear that an attack gate should also detect overblocking or unrelated
quality regressions rather than rewarding indiscriminate rejection.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests check baseline acceptance, regression rejection, per-family metrics,
benign controls, missing-family failure, and malformed cases. The gate is
deterministic; tests establish only the behavior of this fixture and its
thresholds.

## Use It

Pin a representative, versioned test corpus and threat model. Run clean
controls and multiple attack families, preserve class-level metrics, and
make missing data or failed attacks visible rather than silently treating
them as success. Store a machine-readable report with model and pipeline
identifiers, suite version, environment, seed, thresholds, and artifact
hashes. Review threshold changes explicitly; compare changes against a
trusted baseline, and do not let an attack-family change silently rewrite
the acceptance bar.

## Exercises

1. Add a third adversarial example to each family and track a minimum sample
   count.
2. Emit a JSON report containing model and preprocessing versions, then make
   CI archive it on both pass and failure.
3. Add a benign false-positive metric and require a minimum clean utility
   threshold.

## What This Does Not Protect

This lesson is a regression-gate pattern, not a CI-provider integration or a
comprehensive adversarial benchmark. Each family has only two fixed toy
examples and one predetermined perturbation; the reported perturbed accuracy
is not worst-case robust accuracy. Synthetic thresholds are not deployment
standards. A passing gate cannot prove the absence of unknown attacks,
distribution shift, data leakage, or weaknesses in the model-serving
pipeline.
