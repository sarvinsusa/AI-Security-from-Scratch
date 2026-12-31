# Incident Communication and Postmortems

## The Problem

`INC-42` is contained, but the scope of outbound disclosure is still being
assessed. An update that says “no impact” overstates the evidence. Later,
closing a ticket for “improve retrieval controls” does not show that the
change works.

## The Concept

Separate verified facts, unknowns, decisions, and next checkpoints.
Publish updates appropriate to the audience; keep evidence access and
external notification approval separate. In a blameless postmortem,
describe the conditions that made a failure possible and track concrete,
owned corrective actions with due dates and acceptance tests.

**Deep dive: bind evidence to a claim, not just a citation.** The same
isolation log may support “retrieval was isolated” but not “nothing was
disclosed.” Review the exact claim against the evidence and scope. For
completion, require a check bound to the action and, in production, the
changed artifact or rollout revision. Track status separately from
communication: publish accurate in-progress updates even when closure
criteria are not met. Legal and organizational notification deadlines
may apply before scope is fully resolved.

## Build It

`review` checks exact accepted claim/evidence pairs, explicit unknowns,
and nonempty uniquely identified actions with owners and due ticks.
An action is pending without accepted action-bound verification. Pending
actions become overdue at the due tick; unresolved questions or pending
work keep follow-up open. Readiness is a handoff to a closure reviewer,
not actual closure.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
initial: follow-up-open
deadline: overdue-action
verified: ready-for-closure-review
```

The initial update can report isolation while still tracking impact.
At the deadline the action is overdue unless its verification is accepted.

## Prove It

Tests show that a real citation cannot support an unrelated claim,
unknowns keep follow-up open, verification for another action is invalid
at the exact deadline, and missing owners make a plan invalid.

## Use It

Maintain an internal update timeline with timestamp, scope, evidence,
assumptions, decision owner, and next update time. Publish audience-specific
summaries after privacy and legal review as appropriate. Turn postmortem
findings into scoped, repeatable tests and report overdue work to its owner.

## Exercises

1. Draft separate internal and external summaries using the same facts.
2. Add an action to verify impact-detection telemetry.
3. Bind a closure check to a rollout and define what would reopen the incident.

## What This Does Not Protect

The fixture does not assess legal obligations, verify the underlying
records, send notifications, or prove that an accepted mitigation remains
effective. Authoritative closure remains a human decision.
