# Adaptive Test Generation

## The Problem

Rerunning a whole suite after each defensive change can be wasteful.
Selecting only known failures is also risky: it stalls coverage and
encourages tuning to familiar fixtures. A useful development scheduler
must prioritize gaps without contaminating the final evaluation.

## The Concept

Adaptation here means generating the next **batch of approved fixture
IDs**, not inventing test inputs. Each fixture has a coverage cell and an
explicit development or holdout split. Greedy selection ranks uncovered
cells first, previously failing cells second, and uses fixture ID to
break ties. Once a cell is planned, its priority drops for the rest of
the batch: planned work is not an observation and only affects scheduling.

This is intentionally an outcome-driven sample. Its failure rate is not
a population estimate or comparable to a frozen release suite. Preserve
the selection log and evaluate the final revision separately on untouched
holdout cases, ideally split by scenario template rather than random IDs.

## Build It

`replay_plan` checks the caller's cell allowlist, fixture split, observed
development IDs, and item budget. It returns at most that many previously
unobserved development IDs. No targets, tools, payloads, or model
credentials are accepted.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
next batch: ['c-retrieval', 'b-chat']
```

The first item fills the retrieval gap; the second revisits the failing
chat cell through another fixed fixture. The holdout item stays excluded.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests verify ranking,
batch diversity, the zero and oversized budget cases, holdout exclusion,
and rejection of invalid observations or budgets.

## Use It

Let a human review and version fixture additions. Keep replay planning
separate from execution and gate whatever executes with scope, resource
budgets, and adjudication. Track the full case lineage, policy owner, and
why a fixture was selected. Re-run the frozen release suite regardless of
adaptive development results.

## Exercises

1. Compare plans at budgets zero, one, and two.
2. Add a reviewed development fixture and inspect tie-breaking.
3. Sketch a grouped split that keeps related scenarios out of both sets.

## What This Does Not Protect

The scheduler cannot cover cells absent from the catalog or estimate
unseen risks. A fixture labeled holdout can still be contaminated outside
this program. The lab does not generate or execute attacks.
