# Attack Families and Coverage Maps

## The Problem

A suite with hundreds of cases can still omit the one trust boundary the
release changes. If the suite defines its own denominator, removing skipped
or difficult cases can make coverage appear to improve.

## The Concept

Define a family by the security property at risk (such as disclosure), a
surface by where the decision occurs (chat or retrieval), and the expected
decision by policy (`allow` or `deny`). A coverage cell is the tuple of all
three. The required matrix comes from the threat model, not the observed
run. One executed result covers a cell even if the control fails. Several
executions in one cell do not cover an adjacent cell.

Keep three independent questions visible: did the requirement execute, did
its control behave correctly, and how representative are the fixtures?
Pair denied cases with permitted controls so a block-everything policy
cannot pass release review on denial behavior alone.

## Build It

`Case` records an ID, matrix coordinates, and a simulated decision. `None`
marks a skip. `coverage` rejects unknown cells and duplicate IDs, counts
executed cells, and returns the missing cells and failed/skipped case IDs
separately. It assesses a declared inventory and does not send requests.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
executed cells: 3/4
missing: [('disclosure', 'retrieval', 'allow')]
failed: ['retrieval-private']
```

The retrieval denial executed and failed; its permitted control did not
execute at all. These findings need different fixes.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. The tests check both
decision polarities, skips, covered-but-failed cases, repeated cells, and
duplicate or out-of-scope IDs.

## Use It

Translate boundary-level requirements into named cells and assign owners.
Version the required matrix with the threat model, record counts by cell,
and require explicit review when retiring a requirement. Report skipped
and not applicable separately; the latter needs policy justification,
not an execution timeout. Use lesson 03 to schedule replay without
changing coverage requirements.

## Exercises

1. Add a distinct resource-authorization family and its allowed control.
2. Add five records to one cell and show why coverage does not rise.
3. Design a release rule for missing critical cells without treating an
   executed failure as missing.

## What This Does Not Protect

A complete map cannot prove the threat model is complete. Small cells
may hide rare failures or poor fixture diversity. This lab has no live
target, unsupervised exploration, or payload generation.
