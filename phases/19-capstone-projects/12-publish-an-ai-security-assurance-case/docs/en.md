# Publish an AI Security Assurance Case

## The Problem

A release report cites a passing authorization test, a monitoring drill,
and an old recovery result. A newly found monitoring gap contradicts the
drill. A summary that lists only positive evidence overstates assurance.

## The Concept

Write scoped claims, explain why evidence supports them, and disclose
defeaters: observations or assumptions that undercut the argument.
Track gaps separately from contested claims. Publish an audience-appropriate
summary, not the raw private evidence.

**Deep dive:** An assurance case is an argument, not a count of passed
checks. State decision scope, bundle, policy version, environmental
assumptions, and what would reopen the case. Evidence can be correct
but stale or mismatched to deployment. A known material defeater should
keep a claim contested even if positive evidence remains. Use independent
review to resolve contradictory records rather than cherry-picking.

## Build It

For each configured claim, select unexpired evidence for the exact
bundle. An active defeater takes precedence. A claim is supported only
by one current accepted summary; ambiguity and missing evidence remain
visible. The synthetic evidence registry has already been reviewed.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
authorization: supported
monitoring: contested
recovery: evidence-gap
```

Recovery evidence expires at the exact decision tick. Monitoring still
has a passing record, but the defeater is unresolved.

## Prove It

Tests require exact scope, current validity, accepted evidence, and
defeater precedence. Wrong claims and unresolved conflicting summaries
do not transfer support.

## Use It

Submit a publishable Markdown assurance case with one subclaim per
control, reviewed evidence references, gaps and defeaters, ownership,
and expiry. Grade it on traceability, disclosure of limitations, and
whether a reviewer can identify which evidence would change the decision.
Use Phase 13's assurance model and Phase 18's evidence lifecycle.

## Exercises

1. Add a separate deployment-scope and policy-version binding to evidence.
2. Write a defeater for lost alert routing and a condition for resolving it.
3. Produce an external summary that does not expose underlying incident data.

## What This Does Not Protect

The lab does not publish anything, investigate claims, verify evidence
signatures, or certify the release. A supported claim applies only to
its stated scope and current evidence.
