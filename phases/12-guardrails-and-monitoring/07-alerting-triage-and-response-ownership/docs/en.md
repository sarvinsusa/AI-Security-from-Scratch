# Alerting, Triage, and Response Ownership

## The Problem

A detection without an accountable responder often becomes a dashboard
statistic. Retried alerts can page repeatedly, but grouping them badly can
merge unrelated incidents or keep resetting the response clock so a case
never becomes overdue.

## The Concept

Route an initial signal to a named owner or explicit fallback. Group
repeat signals by a stable incident key. Preserve the first deadline and
increment a count instead of starting a fresh timer. The acknowledgment
SLA measures ownership uptake, not mitigation or resolution. Acknowledged
incidents still need a follow-up deadline and a closure condition.

Use a trusted monotonic clock for elapsed time inside one process. In a
distributed system, persist enough timing and delivery evidence to
evaluate deadlines after restart, and distinguish source occurrence from
when the service first received the signal.

## Build It

`Router.record` accepts synthetic service and rule identifiers as the
grouping key. `acknowledge` permits only the assigned owner. `overdue`
returns unacknowledged keys at or beyond the original deadline and a
fallback destination. It does not page anyone or mark delivery complete.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
owner: platform; duplicate count: 2; deadline: 15
escalations: [(('gateway', 'spike'), 'security-oncall')]
```

The first signal arrived at tick 10 and the second at 13. The second
does not extend the deadline to 18; the result becomes due at 15.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover
duplicate timing, boundary behavior, owner-only acknowledgment, distinct
service keys, unknown service fallback, and clock rollback.

## Use It

Define severity by impact, confidence, and urgency. Route to a currently
staffed team; include a runbook link, redacted evidence reference,
affected scope, and next action. Distinguish collector failure from a
quiet workload. In production, use stable delivery keys to deduplicate
escalation notifications, log acknowledgment and ownership transfer,
bound the active incident store, and track both detection-to-acknowledge
and detection-to-mitigate latency.

## Exercises

1. Add a separate mitigation deadline after acknowledgment.
2. Model a claim on an escalated incident without losing the previous owner.
3. Describe when two signals from the same service should remain separate.

## What This Does Not Protect

The demonstration does not send notifications, authenticate the actor,
persist state, or close incidents. Its grouping key is suitable only for
the fixture; production grouping needs tenant, severity, and episode
boundaries where relevant.
