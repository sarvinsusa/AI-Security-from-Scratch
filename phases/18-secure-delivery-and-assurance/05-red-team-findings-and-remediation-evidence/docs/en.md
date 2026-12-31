# Red-Team Findings and Remediation Evidence

## The Problem

A prior review found that the report assistant could approve a forbidden
effect. Someone closes the issue after changing a guardrail, but the
verification applies to an older bundle. Another fix suppresses the
finding only by breaking ordinary work.

## The Concept

Treat remediation as an evidence claim: a specific finding against a
specific candidate now meets the intended policy and preserves legitimate
behavior. Review evidence independently of the person making the change.
Keep a minimized description of the effect and the affected boundary,
not sensitive case payloads in widely visible issue trackers.

**Deep dive: bind evidence to scope and distinguish mitigation from
closure.** A screenshot that shows one denied request says little about
which control made the decision or what happened at the executor. Link
the finding and committed artifact to reviewed retest records that
separately establish the protective outcome and its benign control. A
partial mitigation can reduce exposure while remediation remains open;
record residual risk and route exceptions through Phase 13. Reopen when
the evidence no longer matches deployment or a control regresses.

## Build It

`review` checks the exact finding and bundle, that the reviewer is not
the owner, and that the entire retest record is independently accepted.
Only then inspect `blocked` and `approved_use_works`. The fixture
evaluates provided records; it does not run attacks or retests.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
old evidence: wrong-scope
deny all: retest-failed
verified fix: ready-for-closure-review
```

Fix authors cannot establish closure simply by supplying a passing verdict.

## Prove It

Tests cover a valid retest, wrong finding or bundle, self-review, altered
verdicts, and both types of behavioral failure.

## Use It

Keep a restricted evidence reference, policy scope, fix owner, and
reviewer for each finding. Add independently labeled offline regression
fixtures, and verify the fix is deployed before declaring realized
risk reduction.

## Exercises

1. Add a separate deployment-evidence field to the closure record.
2. Write an acceptance rule for partial mitigation with tracked residual risk.
3. Define a condition that reopens a verified finding.

## What This Does Not Protect

The registry is a trusted fixture. The lab does not authorize reviewers,
verify or reproduce vulnerabilities, calculate severity, or close tickets.
