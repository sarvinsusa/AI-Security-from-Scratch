# Fine-Tuning Data Review

## The Problem

Fine-tuning examples can contain copyrighted or unlicensed text, personal
information, unreviewed safety content, or data collected without appropriate
consent. A technically valid dataset manifest says nothing about whether
records are appropriate to use. Training can memorize sensitive or unwanted
content, and filtering only after a model is trained may be costly or
incomplete.

## The Concept

Review each record against distinct policy dimensions before it enters the
training split:

- source is known and reviewed;
- license is on the approved list;
- consent/usage basis is affirmative;
- privacy/PII status is cleared;
- safety/content review is approved; and
- split and record schema are valid.

The lab differentiates **reject** from **quarantine**. Clear policy failures
(for example, disallowed rights or absent consent) are rejected. Unknown
source, unresolved privacy state, or pending safety review are quarantined
until an authorized reviewer resolves them. A missing review must not turn
into implicit approval.

This pipeline validates metadata and workflow state, not the actual truth or
safety of the text. The labels in this local fixture are synthetic; a real
review workflow needs evidence, reviewer identity, versioning, and an appeal
path.

## Build It

`review_record` first validates the exact record fields and primitive types,
then applies a deterministic sequence of policy checks. `review_batch`
detects duplicate IDs and returns bounded decisions and counts. Text size is
capped; unknown values fail closed. There is no network, external content, or
real personal data.

Separate the responsibilities in a production pipeline: source ingestion
proves where data came from; rights and consent review establish permitted
use; privacy review determines minimization/redaction; safety and quality
review determine suitability; training gates bind the reviewed records to a
release manifest. Do not overload one “trusted” boolean with all these
meanings.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
fine-tuning review: accepted=1 quarantined=3 rejected=2
r-1: accept (review_passed)
r-2: quarantine (source_not_reviewed)
r-3: reject (license_not_allowed)
r-4: reject (consent_not_granted)
r-5: quarantine (privacy_review_incomplete)
r-6: quarantine (safety_review_incomplete)
Only synthetic text is used; metadata review does not itself inspect content truth or quality.
```

The six records deliberately cover one accepted case, three unresolved review
states, and two explicit policy failures.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Seven tests cover an accepted control, unknown source quarantine, disallowed
license, missing consent, unresolved privacy/safety review, duplicate IDs,
invalid schema/split/consent types, and oversized text.

## Use It

Store review evidence alongside stable record IDs: source/license version,
consent basis, PII scan and human-review status, safety category/reviewer,
decision time, policy version, and any redaction transformation. Restrict
access to raw content, define retention and deletion across caches and
derived fine-tuning artifacts, and preserve the ability to trace a released
model to its contributing data snapshot.

Use layered automated screening plus qualified human review for ambiguous or
high-impact data. Re-review when the license, source terms, purpose, or
training use changes. Keep evaluation and fine-tuning data isolated to reduce
contamination. Measure model behavior after training, because record-level
review cannot fully predict memorization or downstream capability changes.

## Exercises

1. Add reviewer ID, review time, policy version, and evidence references;
   reject approval states with missing provenance.
2. Add a redaction state and ensure the training pipeline only accepts the
   post-redaction artifact whose digest was reviewed.
3. Model a rights/consent revocation and identify downstream models, caches,
   evaluation fixtures, and backups that require action.

## What This Does Not Protect

The demo trusts its metadata fields and does not inspect language, verify
licenses, obtain consent, detect PII, or judge safety. A trusted source can
still submit harmful or incorrect content, and automated filters have
false positives/negatives. Review approval is not proof of legal compliance
or model behavior. Keep the decision tied to its policy, evidence, and data
version.
