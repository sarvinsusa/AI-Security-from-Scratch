# Preserve Privacy During Investigations

## The Problem

An `INC-42` responder needs to correlate activity from the same subject.
A reviewer needs only the normalized decision. Giving both the original
prompt or a global user identifier creates an unnecessary copy and new
ways to join records.

## The Concept

Use purpose-specific allowlisted projections, not broad copies with a few
fields removed. Derive role, incident membership, tenant scope, and the
purpose grant from trusted authorization before constructing a view.
Keep originals in a restricted evidence store.

**Deep dive: pseudonymization is not anonymization.** A keyed HMAC over
an unambiguously encoded `(incident, tenant, subject)` tuple supports
correlation within the same scope. The incident and tenant inputs make
the pseudonyms differ across scopes for the same subject, assuming a
protected key. A plain hash of a short or predictable ID is susceptible
to guessing. Even a keyed reference can expose linkage, and count,
timing, or outcome may still identify someone indirectly. Limit access,
export frequency, and retention; manage the key separately from records.

## Build It

`share` checks two configured role/purpose pairs and verifies incident
scope. Outputs contain a known outcome only, except for responders,
who also receive an HMAC reference. The JSON array separates the scope
components unambiguously. The demo key is a public fixture and must not
be reused. The function assumes the caller has already enforced record
and tenant membership.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
responder: outcome, subject_ref
reviewer: outcome
```

Neither role receives the prompt. The reviewer cannot join records using
a subject reference from this view.

## Prove It

Tests verify exact field sets, unchanged output when the prompt changes,
tenant and incident separation, wrong-purpose denials, and invalid
outcomes that would otherwise echo arbitrary text.

## Use It

Separate collection, investigation, and reporting roles. Audit view
access with minimal metadata; use an approved retention deadline or
legal hold process. Reassess the privacy properties of exported and
aggregated views, not just originals.

## Exercises

1. Model access to a specific group of incident exhibits.
2. Define how to preserve necessary linkage during key rotation.
3. Design an aggregate view for low-volume cases with reidentification risk.

## What This Does Not Protect

No IAM, storage encryption, secret distribution, aggregation, or
retention system is implemented. A matching role string in application
input is not proof of authorization.
