# Conduct a Tabletop AI Incident Exercise

## The Problem

A simulated report exposure prompts an incident response exercise.
Participants say they triaged and isolated the boundary, but the review
does not show when isolation took effect or whether evidence was preserved.

## The Concept

Choose a facilitator, incident lead, evidence custodian, and independent
observer. Supply prewritten synthetic updates and define the expected
observations and deadlines before starting. Score observable milestones,
not intent or attendance.

**Deep dive:** Use one run identity and a shared relative clock. For
isolation, measure the observed stop at the affected boundary rather
than the time a change was requested. A late milestone differs from an
unverified or missing one; each failure suggests a different follow-up.
Show what was known at each decision point and avoid grading participants
on facts given only later. The fixture scores milestones independently:
a real exercise also checks dependencies, authority, and evidence quality.

## Build It

Given fixed observations, find the earliest verified nonnegative tick per
required action in the selected run. It is timely at or before its
deadline, late after it, and missing when no verified observation exists.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
triage: timely
isolate: late
preserve: missing
```

An unverified preservation record cannot satisfy the milestone.

## Prove It

Tests cover exact deadlines, late versus missing, unverified observations,
run scope, and unordered observations. Add a negative elapsed-time case.

## Use It

Conduct a discussion-only run with a facilitator and a recorder. Submit
the decision timeline, scorecard, and an owned improvement for each gap.
Use Phase 17's containment and evidence guidance to explain decisions.

## Exercises

1. Add a verified notification milestone.
2. Define a condition for valid evidence-preservation completion.
3. Write a retest plan for the late isolation.

## What This Does Not Protect

The lab does not dispatch actions or measure live response performance.
Timely exercise evidence does not replace a verified operational drill.
