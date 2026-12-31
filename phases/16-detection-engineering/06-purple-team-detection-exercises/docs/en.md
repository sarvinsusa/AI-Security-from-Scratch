# Purple-Team Detection Exercises

## The Problem

An exercise is declared successful because an alert was visible somewhere.
It may have come from an unrelated run, appeared too late, or fired on
every routine control as well. A repeatable exercise needs an evidence
contract, not a screenshot.

## The Concept

For this lesson a facilitator chooses a fixed, pre-reviewed tabletop case
and an independent observer records the actual notification. No action is
dispatched. Specify correlation IDs, expected rule, start, deadline, and
negative controls up front. Assign an owner for each expected signal.

**Deep dive: decompose missing versus late.** Measure end-to-end latency
to the chosen observation point, such as a notification or analyst queue,
not the time an upstream event was emitted. When a timely rule is absent,
inspect fixed stage evidence for collection, normalization, matching, and
delivery. A later matching observation is late; a different rule or a
previous exercise's record proves neither coverage nor latency. Include
matched run and case identity even with a unique rule name.

## Build It

`assess` accepts fixed observation records with run, case, tick, and rule.
Ignore unrelated or pre-start records. For positive cases distinguish
`observed`, `late`, and `missing`. A negative control must have no
observations in the inclusive window regardless of rule.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
policy-denial: observed
telemetry-gap: late
routine: quiet-control
```

The gap signal exists but misses the exercise deadline; it should not be
reported as timely coverage.

## Prove It

Tests cover exact deadline, mismatched IDs and rule, pre-start records,
late evidence, and quiet versus noisy controls.

## Use It

Assign time and evidence owners. After the tabletop, file remediation for
missed signals, latency, or noisy controls. Replay only approved fixtures
through a defensive test pipeline and compare with the same criteria.

## Exercises

1. Add a positive case with missing observations.
2. Separate collection time from analyst notification time.
3. Design an exercise scorecard that reports quiet controls and misses separately.

## What This Does Not Protect

The fixture proves neither live-system behavior nor analyst response.
It does not verify notification authenticity, dispatch probes, or validate
any external target.
