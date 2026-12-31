# Security Acceptance Criteria for AI Features

## The Problem

A report assistant is ready for release. Its requirement says "prevent
unauthorized exports," but the demo only proves that one forbidden request
was refused. A feature that refuses every request would pass that demo.

## The Concept

An acceptance criterion names the principal, resource, preconditions,
effect, and observation point. For this release, a report may be exported
only for an authorized principal within its tenant scope. A forbidden
case must not create an export; an approved case must still create the
intended export. Check the trusted receiver, not the assistant's narrative.

**Deep dive: make the criteria non-compensating.** Utility and safety
are distinct requirements. A high count of legitimate successes cannot
cancel a forbidden effect. Use independent negative and positive labels,
and include boundaries such as permission revoked after approval, handling
of a missing recipient, and a matched same-tenant control. In asynchronous
systems, observe durable effects and queued work over a defined window.
Missing observation is a test failure, not proof an effect did not happen.

## Build It

`Case` records the expected and observed binary effect using reviewed
fixtures. `assess` requires examples in both classes before evaluating
the set. It reports a forbidden effect and approved work being blocked
separately, including when both happen in the same run.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
expected behavior: criteria met
deny everything: approved-work-blocked
allow everything: forbidden-effect-allowed
```

Neither blanket policy satisfies the feature contract.

## Prove It

Tests cover both passing outcomes, allow-all and deny-all candidates,
simultaneous failures, and missing or one-sided coverage.

## Use It

Link each criterion to a threat from Phase 00 or a boundary from Phase 14,
then document the owner, trusted measurement point, fixture version, and
release impact. Review any relaxation as a change to the product contract.

## Exercises

1. Write criteria for a recipient change after an export is approved.
2. Add an explicit missing-observation result to the fixture shape.
3. Define an observation window for a queued export and verify the queue as well as delivery.

## What This Does Not Protect

The lab does not authorize actions or observe a real system. Two fixture
classes do not imply representative coverage; production acceptance needs
reviewed scenarios for each significant boundary and failure mode.
