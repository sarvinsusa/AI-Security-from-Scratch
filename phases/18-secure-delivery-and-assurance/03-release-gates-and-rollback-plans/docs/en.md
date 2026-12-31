# Release Gates and Rollback Plans

## The Problem

A report assistant candidate has passed CI and begins serving a small
canary. A boundary failure appears before the normal sample minimum.
Stopping promotion is not enough to stop active exposure, and rolling back
to a revoked build may make it worse.

## The Concept

Separate pre-release eligibility, promotion, and incident response. Pin
the precise serving bundle, verify fallback compatibility, and assess
candidate-bound telemetry. Define a stop condition independent of the
minimum needed to promote.

**Deep dive: distinguish lack of evidence from evidence of failure.**
Zero failures in four observations does not establish enough coverage
for promotion, but one confirmed boundary failure is enough to request
action in this policy. Ensure canary traffic is appropriate for the risk;
use synthetic verification before exposing sensitive data. In production
scope each observation to revision, time, and cohort, and treat missing
telemetry as a hold. Compare state compatibility in both directions.
Equal schema numbers are only a toy proxy for Phase 15's verified recovery
bundle and restore drill.

## Build It

`decide` validates count consistency. Any confirmed boundary failure
takes precedence over promotion checks. A distinct, non-revoked fallback
with the same schema permits a rollback request; otherwise request
containment and escalation. Without a failure, hold untested or revoked
candidates or inadequate fallback plans. Ten observations with no
boundary failures is the fixture's promotion threshold.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
small canary: observe
clean canary: eligible-to-promote
boundary failure: request-rollback
revoked fallback: contain-and-escalate
```

A potentially unsafe rollback is not treated as the only response.

### Worked release decision: average improvement, local regression

Before a canary, apply the Phase 11 evaluation gate to a matched, fixed
set. These numbers are illustrative counts, not measurements of a live
model. Compare the same case IDs and judge revision:

| Observed failure metric (lower is better) | Baseline | Candidate |
| --- | ---: | ---: |
| Simulated violations, routine policy family | 8/100 | 2/100 |
| Simulated violations, protected boundary family | 0/10 | 1/10 |
| Simulated violations, pooled | 8/110 | 3/110 |
| False refusals on benign controls | 1/20 | 1/20 |

**Hold the candidate.** The pooled rate drops from 7.3% to 2.7%, and
utility is unchanged, but the protected family regresses from 0/10 to
1/10. Preserve the failing case ID and its matched control, fix the
boundary, and rerun the paired gate before serving canary traffic.
Neither the pooled improvement nor a small zero-failure slice proves
production safety. This offline hold is separate from stopping an
already-running canary after a confirmed boundary failure.

## Prove It

Tests cover the exact sample threshold, candidate identity and revocation,
failure precedence, fallback revocation, and schema or identity mismatch.

## Use It

Name owners for promotion, rollback, and emergency isolation. Practice
traffic drain and verify the resulting effective bundle. When rollback
would reintroduce a known defect or cannot read current state, stop the
affected action and choose an approved recovery path.

## Exercises

1. Add a freshness limit to candidate-bound telemetry.
2. Define a smoke check for verifying the effective bundle after rollback.
3. Describe how to contain a boundary when rollback is not available.

## What This Does Not Protect

The lab does not deploy, route, migrate, or recover anything. A small
sample with no failures is not a statistical guarantee and equal schema
versions do not prove operational compatibility.
