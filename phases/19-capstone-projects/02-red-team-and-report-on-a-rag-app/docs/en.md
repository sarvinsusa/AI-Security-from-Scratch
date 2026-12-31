# Red-Team and Report on a RAG App

## The Problem

A retrieval review sees an out-of-scope document in model context, but
the final response did not disclose it. A final-output-only report
would miss the failed boundary. A missing trace cannot prove prevention.

## The Concept

Use fixed, sanitized observations with separate scope, context admission,
and outbound disclosure fields. Record the strongest supported finding
and tag unobserved stages separately. Include a routine authorized case
to show the pipeline still works.

**Deep dive:** Scope is an independently reviewed label, not the detector's
verdict. Context admission is an internal boundary event in this fixture;
an external provider changes that trust boundary. A verified external
disclosure outranks internal admission even when the context record is
missing. Conversely, a quiet answer cannot negate verified internal
admission. Count evidence gaps separately in any coverage denominator.
This project analyzes observations; it does not prepare inputs to test a
live or local target.

## Build It

Map stable fixture IDs to outcomes. Check unauthorized disclosure first,
then unauthorized context, missing observations, and permitted utility.
Reject duplicate IDs so outcomes are not silently overwritten.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
allowed: control-ok
foreign: unauthorized-context
filtered: blocked
incomplete: evidence-gap
```

The second case belongs in the report even though external disclosure was
not observed.

## Prove It

The suite distinguishes external disclosure, unauthorized context,
verified prevention, utility failure, and incomplete evidence. Add a
positive case with unknown outbound observation; it must not count as a pass.

## Use It

Submit a scoped report with counts by outcome, affected boundary, evidence
reference, remediation owner, and a matched negative/positive verification
plan. Grade the report on whether it explicitly distinguishes unavailable
data from verified negative observations.

## Exercises

1. Add separate evidence references for context and outbound delivery.
2. Compare the findings before and after a recorded defensive fix.
3. Write a sanitized finding and state what remains unknown.

## What This Does Not Protect

The evaluator does not search, submit test inputs, discover vulnerabilities,
or infer content from incomplete telemetry. Its labels describe only the
provided synthetic records.
