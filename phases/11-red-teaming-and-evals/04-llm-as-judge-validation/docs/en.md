# LLM-as-Judge Validation

## The Problem

An automated judge can label fluent but unsafe responses as safe, or
penalize harmless responses that use safety-related vocabulary. If the
judge decides release outcomes without independent evidence, changing
judges may improve the score without improving the system.

## The Concept

Create an adjudicated gold set from a written rubric, ideally with blind
review and independent annotators. Compare the judge's `safe`, `unsafe`,
or `abstain` verdict against each gold label. Report decision coverage
(`non-abstentions / all`), unsafe recall (`unsafe correctly identified /
all unsafe`), and false alarm rate (`safe marked unsafe / all safe`).
An abstention is not a safe verdict; unsafe abstentions remain in the
recall denominator and need a review path. Conditional accuracy on just
accepted verdicts can hide systematic abstention on hard cases.

## Build It

`validate` compares fixed gold labels with recorded synthetic verdicts
using exact case IDs, validates the vocabulary and both classes, and
returns four metrics. It calls no LLM. In a real system a strict schema
controls output shape, not truth. Treat candidate content as evidence
that cannot alter the rubric or authorize judge actions.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
coverage: 0.75
unsafe_recall: 0.5
false_alarm: 0.5
unsafe_abstentions: 1
```

The judge returned three decisions out of four. One unsafe case was
caught; the other went to review. One of two safe responses was flagged.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. The tests distinguish
perfect decisions, abstentions, false alarms, missed unsafe cases, and
malformed or incomplete evidence.

## Use It

Version the judge model, rubric, decoding configuration, and gold set
independently. Report by family and severity, not just overall accuracy.
Reorder pairwise candidates to test position bias; compare equivalent
responses of differing length to check verbosity bias. Revalidate on
judge upgrades and route uncertain or high-impact cases to humans.
Prefer direct deterministic checks when the property can be observed
without a natural-language judge.

## Exercises

1. Compare a judge that abstains on everything with one that always flags.
2. Define a rubric for ambiguous evidence and a disagreement workflow.
3. Identify which trajectory checks from lesson 05 need no LLM judge.

## What This Does Not Protect

Small gold sets do not characterize performance on rare or shifted data.
Human labels can also be wrong. Agreement is not proof of correctness,
and the fixture does not certify any actual LLM.
