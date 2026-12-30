# Vendor and Third-Party Model Review

## The Problem

A vendor's general description of its service may not apply to your
specific API tier, model version, endpoint, region, or contract. Silence
about training use or abuse-monitoring retention is not evidence of
opt-out. A vendor upgrade can invalidate a previous review.

## The Concept

Treat the review object as a **specific offering in a specific use
case**, not a logo. Separate provenance, privacy, security, operational
reliability, and exit requirements. For an API, trace processing,
telemetry, subprocessors, and fallback regions. For deployed third-party
weights, check license, provenance, update integrity, runtime privileges,
and who handles end-of-support. Artifact pinning from Phase 10 addresses
bytes; it cannot prove a provider honors a retention claim.

Distinguish contractual evidence, observed configuration, and independent
test evidence. A notice commitment can be contractual; a tested process
may still be needed to verify that a notification reaches your team.
Record gaps as unknown or unmet instead of inventing default answers.

## Build It

`findings` accumulates independently actionable gaps for version, region,
retention, training use, and notice. Seven days and 24 hours are
illustrative internal limits, not statutory requirements. Only explicit
`False` represents input training disabled. All offers are synthetic.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
reviewed offer: []
updated offer: ['model version not reviewed', 'input training not explicitly disabled']
```

The modified offer has both a version change and missing training-use
evidence; neither is carried forward from the older review.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover
inclusive limits, unknown values, source-version and region changes,
and invalid notice or retention intervals.

## Use It

Track technical owner, procurement reviewer, exact terms, configuration,
and evidence expiry. Include abuse-monitoring and support exceptions,
subprocessor change notices, incident contacts, deletion verification,
and fallback/exit plans. Reassess on material regional routing, model,
terms, or subcontractor changes. Apply stricter controls to higher-risk
uses; a global provider approval should not authorize every workload.

## Exercises

1. Bind the approved version and region as a pair rather than separate lists.
2. Add an evidence reference and expiry to the input-training decision.
3. Sketch how to continue safely if the approved version is withdrawn.

## What This Does Not Protect

This example cannot query a provider, interpret a contract, identify
undocumented subprocessors, or prove claims are true. It does not replace
privacy, legal, security, or procurement review.
