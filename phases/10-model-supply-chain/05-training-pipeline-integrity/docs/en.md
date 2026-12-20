# Training Pipeline Integrity

## The Problem

A trustworthy model release depends on more than a signed final file. Data,
preprocessing, training code, configuration, and packaging can each change
the result. Without linked provenance, a release team may not know which
inputs produced a model or whether an unreviewed recipe was substituted.

## The Concept

Represent the build as ordered receipts. Each receipt names a stage, hashes
its input and output, binds the approved configuration, and references the
previous receipt. The final output digest then traces back through
`package ← train ← transform ← ingest ← source snapshot`. Reordering,
omitting, or editing a receipt breaks the expected chain.

This lab uses canonical JSON and SHA-256 for deterministic tamper evidence.
An unkeyed hash chain is **not authenticated**: an attacker able to rewrite
all receipts can recompute it. Anchor or sign the final provenance with a
trusted builder identity (lesson 02), isolate build workers, and bind
source-control and artifact identities in production.

## Build It

`seal_stage` computes one receipt digest over the stage fields. `verify_chain`
requires the exact stage order, expected source and configuration digests,
matching inter-stage inputs, and a valid previous-receipt link. It returns
the packaged model digest only when every link verifies.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
pipeline result: 7595875ff337
altered receipt: stage package: receipt mismatch
```

The returned digest is abbreviated for display. Changing the package
receipt without recomputing its chain causes verification to stop.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests check the full
chain, altered and reordered receipts, unapproved configuration, changed
source data, and missing stages.

## Use It

Emit provenance from the builder rather than accepting a submitter's
self-description. Include source revision, clean build environment,
dataset and preprocessing digests, training code and config, dependency
inventory, evaluator identity, and output artifact. Authenticate the
final statement, protect builder credentials, and retain enough evidence
for an independent rebuild or incident investigation. Separate training
and publication permissions.

## Exercises

1. Add a validation stage before packaging and make it mandatory.
2. Bind a source revision and AI-BOM digest into the final signed statement.
3. Explain why deterministic hashes alone do not prove who ran the build.

## What This Does Not Protect

The fixtures are synthetic and the chain is unauthenticated. A correctly
linked pipeline can still train poisoned data, use compromised code, or
produce a low-quality model. Provenance supports attribution and
reproducibility; it is not itself a quality or privacy guarantee.
