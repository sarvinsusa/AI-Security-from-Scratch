# Security Cases and Evidence Bundles

## The Problem

Passing tests alone do not say what a release can safely claim. A report
may refer to the wrong build, or the evidence may have changed after
approval. Reviewers need an argument that ties scoped claims to specific
evidence.

## The Concept

Separate **claim**, **argument**, and **evidence**. A bounded claim says,
for example, “this deployed retrieval configuration does not return
documents outside the authenticated tenant on enumerated paths.” The
argument explains how mandatory authorization plus the checked cache key
supports it. Tests and config attestations are evidence. A negative
test alone is weak unless permitted controls confirm the path still works.

Track assumptions and disconfirming results. If the claim assumes current
resource grants, stale cache behavior is a defeater, not an unrelated test.
An evidence manifest binds claim, release, digest, and verdict. A digest
protects consistency only relative to a trusted manifest: whoever can
replace both bytes and digest can make them match.

## Build It

`gaps` checks a separately required claim set against exhibit records and
their exact bytes. It reports missing exhibits, wrong release or claim,
digest mismatch, and a non-passing verdict. The fixture passes trusted
manifest records and byte arrays in memory.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
original: {}
altered: {'isolation': 'evidence digest mismatch'}
```

The altered exhibit is rejected before its verdict can be used.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Confirm genuine,
missing, modified, incorrectly scoped, and failed exhibits remain distinct.

## Use It

Write release claims from Phase 00 threat assumptions. Include both
positive and negative tests and link Phase 11's reproducible reports.
Use Phase 10 signing to authenticate an evidence manifest, restrict raw
exhibits, and keep replacement history. Require review of residual risks
even if required exhibits are complete.

## Exercises

1. Add a logging claim and test withholding only that exhibit.
2. Write an argument with a clear defeater and an evidence owner.
3. Design an authenticated evidence handoff that does not expose transcripts.

## What This Does Not Protect

The lab checks consistency, not whether the test really ran, whether its
method was sound, or whether unknown threats exist. It does not sign the
manifest or perform compliance review.
