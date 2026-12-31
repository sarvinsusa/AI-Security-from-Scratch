# Build a Model Supply-Chain Gate

## The Problem

A model deployment has an approved display name, but the artifact bytes
can change independently. Even an intact, previously approved bundle may
now be revoked.

## The Concept

Bind provenance, inventory, and evaluation to immutable artifact identity.
Require independently accepted release records and check revocation
before returning eligibility. A digest proves equality to the reviewed
bytes, not who built them or whether they are safe.

**Deep dive:** A deployer receives bytes, the evidence subject digest, and
trusted verification state from distinct paths. A signature over metadata
does not help if the subject is not the exact bundle being loaded or the
signer is not authorized for that evidence type. Verify the artifact that
execution will actually open, pin dependencies, and guard against review
and load reading different versions. Track the freshness of revocation and
fail closed on unavailable mandatory evidence.

## Build It

Hash an inert byte string with SHA-256. Check the digest, revocation,
exact allowlisted release record, approved builder, inventory, and
evaluation. The fixture constructs its known-good approval from fixed
bytes; never generate approval from arbitrary candidate input.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
approved: eligible
different: digest-mismatch
revoked: revoked
```

The last result proves that earlier approval cannot override revocation.

## Prove It

Tests verify exact bytes, changed artifact, revoked digest, untrusted
provenance, and missing evidence. Add a test showing that a change to an
accepted evaluation verdict requires separate approval.

## Use It

Submit a release manifest and decision table. Show which producer vouches
for each claim, how deployment refers to the exact reviewed bytes, and
what happens when a digest is revoked. Build on Phase 10 provenance and
Phase 15 admission policy.

## Exercises

1. Bind the approval to a deployment environment.
2. Add an evaluation deadline with an exact-boundary test.
3. Explain how to handle revocation during rollback.

## What This Does Not Protect

No artifact is loaded or executed. The registry is a trusted fixture, not
a digital signature, transparency log, vulnerability scan, or deployment
authorization service.
