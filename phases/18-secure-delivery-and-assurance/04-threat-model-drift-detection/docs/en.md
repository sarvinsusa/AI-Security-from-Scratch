# Threat-Model Drift Detection

## The Problem

The assistant already calls the reports service, so a deployment diff
shows no new endpoint. The tool's authority changed from read to write.
A threat-model review keyed only to hostnames misses the change.

## The Concept

Represent directed data flows with the attributes that matter for trust:
sender, receiver, data classification, and expected effect. Compare the
reviewed inventory with the current effective inventory. A change in
authority, sensitivity, or direction should be visible even when the
connection stays the same.

**Deep dive: choose a canonical representation.** Treat a flow as a
semantic tuple rather than one line of loosely formatted configuration.
Normalize stable service identities and enum values before comparison.
Environment overlays, feature flags, connector grants, and approval
policy can change effective behavior after compilation. Require the
inventory to describe the effective configuration, and record provenance
so the comparison cannot accidentally use an unrelated deployment.
Removal can matter, too: deleting a security inspection or audit flow
can weaken a design rather than simplify it.

## Build It

`Flow` is a frozen, orderable record. `diff` returns additions and
removals as two sorted lists. Changing a field is represented as
removal of the old tuple and addition of the new one. No automatic risk
decision is made from the change.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
added: assistant -> reports [internal/write]
removed: assistant -> reports [internal/read]
```

The endpoint pair did not change, but the authority did.

## Prove It

Tests cover stable inventories, changed effects, changed classification,
reversed direction, and removal without replacement.

## Use It

Keep reviewed flows beside the Phase 14 boundary inventory. Route
changed flows to owners and require updated mitigations and tests before
adopting a new baseline. Compare the deployed effective inventory
periodically as well as during code review.

## Exercises

1. Add a tenant scope to the flow identity.
2. Design evidence showing a feature flag changed effective permissions.
3. Model loss of an audit edge with no new connections.

## What This Does Not Protect

No topology is discovered here. Unrepresented attributes, omitted edges,
or inaccurate inventory sources can conceal drift. An unchanged inventory
does not guarantee unchanged implementation behavior.
