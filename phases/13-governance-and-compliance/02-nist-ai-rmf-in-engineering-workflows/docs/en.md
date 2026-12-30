# NIST AI RMF in Engineering Workflows

## The Problem

Mapping a ticket to a framework function does not show that a control
exists or works for the deployed configuration. A particularly common
gap is presenting evaluation from a prior release as current evidence.

## The Concept

The [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) is a voluntary
risk-management framework. Its four functions are not a linear checklist:
GOVERN is cross-cutting, and new findings can send a team back to MAP,
MEASURE, or MANAGE. An organization can define a use-case profile to
prioritize outcomes without claiming the profile implements the entire RMF.

| Function | Example engineering activity | Lab evidence |
| --- | --- | --- |
| GOVERN | Assign risk ownership and decisions | Owner and policy record |
| MAP | Describe context, users, and plausible harms | Context and harms record |
| MEASURE | Evaluate risks and control behavior | Candidate-bound evaluation |
| MANAGE | Prioritize treatment and monitor residual risk | Treatment and rollback plan |

For example, when read-only drafting gains write authority, MAP revisits
affected resources, MEASURE runs updated trajectory tests, and MANAGE
establishes rollout and rollback thresholds. GOVERN determines who is
authorized to accept the remaining risk.

## Build It

`PROFILE` is a local evidence contract, not an official NIST control list.
`gaps` requires all four entries, the expected evidence type, matching
release, and explicit approval. It treats those approval flags as trusted
fixture inputs, not self-attestations from a candidate.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
r1 gaps: []
after substituting older evaluation: [('MEASURE', 'wrong kind or release')]
```

An approved report for `r0` cannot satisfy the gate for `r1`.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover all
four evidence types, missing records, prior-release evaluation, wrong
kind, and pending approval.

## Use It

Select relevant outcomes in the official framework, record why they
matter, and turn them into owned backlog items and measurable checks.
Bind evaluation and rollback evidence to immutable release identifiers.
Decide risk tolerance independently of the pass rate from Phase 11.

## Exercises

1. Map a rollback exercise and an escalation runbook to the profile.
2. Add an independently approved use-case context record.
3. Define a workflow for updating a profile when a new harm is identified.

## What This Does Not Protect

A clean profile shows only that this example's required records were
present and approved. It does not establish RMF conformance, certification,
effective governance, or completeness of the selected outcomes.
