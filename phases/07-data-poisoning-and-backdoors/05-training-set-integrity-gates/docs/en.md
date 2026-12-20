# Training-Set Integrity Gates

## The Problem

Training pipelines often pass through object stores, preprocessing jobs,
deduplication, sampling, and train/validation/test splits. A changed file,
duplicate record, wrong split, or stale manifest can silently change the
dataset used for a release. Comparing a file to a digest calculated from that
same untrusted file does not detect tampering: the attacker can change both.

## The Concept

This gate uses a separately trusted release manifest containing a release ID,
schema version, row count, and SHA-256 digest. The digest covers canonical
JSON bytes for the ordered row list, so both row content and order are bound.
The release is accepted only if:

1. the manifest exactly matches the trusted release reference;
2. row count matches;
3. the computed digest matches; and
4. structural checks pass.

Structural checks require exact row fields, unique sample IDs, valid labels
and split names, both classes, bounded text, no group shared between splits,
and no exact normalized text duplicated across splits. Group-aware splitting
prevents examples from the same person/source from appearing in both train
and test, which otherwise leaks near-duplicates and overstates generalization.

The digest establishes snapshot integrity relative to a trusted value. It
does not establish that the data is representative, unbiased, licensed,
private, correctly labeled, or free of backdoors.

## Build It

`code/main.py` keeps an approved synthetic release and its trusted manifest
in code. The function `canonical_rows` sorts object keys, uses compact UTF-8
JSON, and preserves array order. `validate_rows` checks schema and split
leakage; `verify_release` checks the trusted manifest, structure, count, and
digest. It reports a bounded reason code rather than silently accepting a
modified release.

In a real system, the trusted manifest belongs in a separately controlled
release record or signature—not beside attacker-editable rows in the same
untrusted object. Hashes are only as trustworthy as their reference and
verification path.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
approved release: True (release_accepted)
modified release: False (dataset_digest_mismatch)
manifest row count: 6
A matching digest proves snapshot integrity, not data quality or safety.
```

The clean fixture passes. Changing one text field while retaining the
approved manifest fails the digest gate.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover the trusted release, content/order tampering, untrusted or
malformed manifests, row-count mismatch, group/text split leakage, duplicate
IDs, invalid labels, and row shape.

## Use It

Version every stage: raw source snapshot, parser and transformation code,
normalization, deduplication, sampling, split assignments, labels, and final
training artifact. Hash canonical representations and record stage outputs
in an immutable lineage manifest. Verify the manifest in CI and again at
training time so a release artifact cannot be swapped after approval.

Use group-aware and time-aware splits where appropriate. Search for exact
duplicates and near-duplicates across partitions, verify class coverage, and
keep a final evaluation set isolated from training and tuning. A digest check
is a release integrity gate; pair it with the provenance review in lesson 04
and rights/privacy/safety review in lesson 07.

## Exercises

1. Add parser, tokenizer, and label-schema versions to the release manifest.
2. Add a deterministic near-duplicate fixture across splits and explain why
   exact text hashing alone misses it.
3. Move the trusted manifest outside the dataset directory and authenticate
   it with a signature from a release key.

## What This Does Not Protect

The lab's reference manifest is a code fixture, not an external trust anchor.
A trusted digest can faithfully describe a poisoned dataset. Exact duplicate
checking does not identify semantic duplicates or leakage through derived
features. Split validation cannot detect every form of evaluation
contamination. The gate provides reproducibility and tamper detection, not a
judgment that the training data is safe.
