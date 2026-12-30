# Model Cards, Limitations, and Change Control

## The Problem

A model card can accurately describe a prior release and still mislead
users about the one running today. Even when weights stay fixed, a
changed prompt, retrieval configuration, or tool policy changes what the
system can do and may invalidate the old evaluation.

## The Concept

Publish an intended use, evaluated populations and conditions, metrics
with denominators, known failure modes, and unsupported uses. A limitation
should tell the reader what evidence is absent or where performance
degrades. “English only” in this fixture scopes a claim; it does not
magically prevent other languages from reaching the system. Enforce
hard exclusions independently when policy requires them.

Separate model-level facts (weights, evaluation methodology) from
deployment-level facts (prompt, enabled tools, policy, and user population).
A release identifier should identify an immutable combination. Diff
against the approved baseline, require fresh evidence where needed, and
record who decided to ship or reject. An evaluation result by itself
does not authorize a rollout.

## Build It

`review` compares four fields, rejects incomplete cards, and prevents
changed content from reusing the baseline release ID. A trusted set of
evaluated release IDs stands in for independently verified evidence.
The result says whether a candidate is ready for review, not approved.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
with old evidence: (('policy',), 'require candidate evaluation')
with candidate evidence: (('policy',), 'review ready')
```

The policy changes while weights are fixed. Evidence for the baseline
cannot automatically cover the new release.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests verify
unchanged cards, stale evidence, intended-use changes, ID reuse, and
missing limitations.

## Use It

Pin the model, application configuration, evaluation corpus, and policy.
Tie the published card to the artifact users actually receive. Include
per-slice measurements and uncertainty from Phase 11, link the accepted
limitations to incident triggers, and define rollback criteria before a
staged rollout. Archive prior cards so incident reviewers can reconstruct
what was known when a release shipped.

## Exercises

1. Add a prompt version and require review when only that version changes.
2. Draft a measurable limitation with an audience and an unsupported use.
3. Define when a new rollout needs reevaluation rather than a docs correction.

## What This Does Not Protect

A card is not runtime enforcement or a guarantee of performance. The
fixture does not verify evaluation quality or prevent a publisher from
reusing a release ID outside this comparison.
