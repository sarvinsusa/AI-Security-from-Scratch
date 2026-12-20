# Data Provenance and Contributor Trust

## The Problem

Training pipelines often merge records from vendors, users, public sources,
and internal annotation teams. If a record's contributor or history is
unknown, investigators cannot bound who supplied it, reproduce an incident,
or apply source-specific limits. A `contributor` string inside a row is not
proof of origin: it can be copied or changed.

## The Concept

The lab binds each synthetic record's ID, contributor, label, text, and nonce
into canonical JSON and verifies an HMAC using a contributor key stored in a
trusted registry. It rejects unknown contributors, modified payloads,
replayed nonces, duplicate sample IDs, invalid labels, oversized text, and
contributors over quota.

These are separate properties:

- **Integrity:** the signed fields match what the key holder signed.
- **Provenance:** the registry maps that key to an expected source identity.
- **Trustworthiness:** the source and its label/content are acceptable under
  policy.

HMAC establishes the first property and helps bind the second. It does not
prove that a contributor's label is correct or content benign. A compromised
or malicious registered contributor can sign poisoned data.

## Build It

`canonical_payload` selects the exact signed fields and serializes them with
sorted keys, compact separators, and UTF-8. `IngestionGate` verifies the
signature before updating nonce, ID, and quota state. Rejected records do not
consume those state entries. Nonces are scoped to a contributor, while sample
IDs are globally unique inside this in-memory gate.

The gate uses a constant-time signature comparison and a strict text-size
limit. Its quota is a policy control, not a trust score. In production the
registry and quota configuration must be separately protected and changes
audited. Shared-secret HMAC does not provide non-repudiation because the
verifier also knows the signing key.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
sample-1: accepted
sample-2: signature_mismatch
sample-1: duplicate_sample_id
sample-3: unknown_contributor
A valid signature proves key possession and payload integrity, not label truth.
```

The first record is valid. The second changes content after signing. The
third reuses a sample ID, and the fourth names a contributor absent from the
trusted registry.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Seven tests cover accepted signed records, tampering, unknown contributors,
nonce replay, duplicate IDs, quotas, schema/label/size limits, and invalid
quota configuration.

## Use It

Use an authenticated ingestion channel and bind contributor identity to
managed credentials, not self-asserted row fields. Record source version,
collection time, transformation/parser versions, consent/license state, and
annotation lineage in a manifest. Rotate and revoke keys, define who can
approve registry changes, and keep key identifiers rather than secrets in
training artifacts.

Use quotas and anomaly detection to limit concentration, while treating
these as signals rather than truth judgments. Keep raw source evidence under
appropriate access and retention controls. An auditor should be able to
reconstruct how an example entered the dataset without retaining unnecessary
personal content in general-purpose logs.

## Exercises

1. Add key IDs and a rotation window; reject a revoked key while preserving
   historical verification.
2. Add a signed source version and parser version to every record.
3. Design an incident query that finds all models and releases containing a
   contributor's records.

## What This Does Not Protect

An HMAC is only as trustworthy as key issuance, storage, and revocation.
Compromised registered contributors can sign malicious examples. The
in-memory nonce/ID state is not durable or safe across workers, and a per-key
quota can be bypassed by multiple identities. Provenance cannot establish
truth, consent, licensing, or safety; those require independent review.
