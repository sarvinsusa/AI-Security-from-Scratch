# AI System Inventory and Risk Tiers

## The Problem

A model registry describes model artifacts but not what a deployed system
does with them. Two applications can use the same weights: one drafts
internal text and another acts on customer accounts. Reviewing only the
shared model misses the different data exposure, authority, and harms.

## The Concept

Inventory the **deployed use case**. Give it a stable system ID and owner,
then link its environments, model and prompt versions, data categories,
vendors, tools, affected population, and intended decisions. The system ID
persists across releases; a release ID identifies one configuration.

The lab uses three internal review tiers with non-compensating rules:

| Signal | Minimum tier |
| --- | --- |
| Consequential decision or external write | Enhanced |
| Sensitive data only | Standard |
| None of these declared signals | Basic |

Take the highest applicable tier. Low sensitivity cannot cancel
transaction authority. Missing information is not a negative answer. A
tier determines review depth, not whether deployment is legal or safe.
It is separate from inherent risk before controls and residual risk after
tested controls.

## Build It

`System` describes a declared deployment. `inventory` checks identity,
ownership, purpose, unique IDs, and explicit Boolean signals. It routes
those records by rule precedence. There is no network or discovery API.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
drafting: standard
after enabling writes: enhanced
```

The model and sensitive dataset did not change. Enabling an external
effect was enough to change the review route.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Check the baseline,
each escalation path, unknown input, and missing or duplicate ownership
records.

## Use It

Reconcile declared inventory against actual deployment and procurement
records. Link an owner and named backup to each use case and date each
assessment. Reopen review when capability, intended use, audience, vendor,
or data changes. Connect Phase 09 data-flow inventories and Phase 06 tool
grants to the deployment record rather than making copies that drift.

## Exercises

1. Create two deployments sharing a model but with different tool grants.
2. Add an exposure signal without allowing it to lower a higher tier.
3. Define evidence needed to downgrade a use case and who can approve it.

## What This Does Not Protect

The lab cannot discover shadow AI, verify declarations, calculate residual
risk, or assign a regulatory classification. Thresholds are illustrative.
