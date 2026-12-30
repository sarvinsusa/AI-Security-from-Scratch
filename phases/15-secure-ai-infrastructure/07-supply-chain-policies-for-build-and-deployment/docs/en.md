# Supply-Chain Policies for Build and Deployment

## The Problem

A deployment references an artifact that passed a scan last week. If the
evidence was for a different artifact, a mutable name, or an untrusted
builder, the scan is not a reason to admit this deployment. Passing staging
does not constitute production approval.

## The Concept

Build policy governs how an artifact is produced. Deployment policy
governs whether that exact artifact may run in a particular environment.
Use immutable artifact identifiers, authenticated provenance, an inventory,
and independently scoped review evidence. See the [SLSA provenance model](https://slsa.dev/spec/v1.0/provenance)
for an example of build evidence structure.

**Deep dive: verify the evidence envelope and its relationships.** An
attestation verifier authenticates authorized signers and interprets trusted
predicate types. Then policy compares the attested subject digest to the
digest in the deployment request. A valid signature on the wrong subject or
predicate must not satisfy a gate. A trusted builder identity alone is not
enough; pin the expected workflow or recipe, lock dependencies, and ensure
the deployment actually uses the same digest. Scan freshness, policy version,
and approval authority require their own checks in a real gate.

## Build It

`Evidence` represents already authenticated and combined records for one
subject; fixture artifact names stand in for digests. Require a known
environment, exact artifact match, approved builder/recipe, and passing
inventory and scan evidence. Production additionally requires its own
approval. Unknown environments fail closed.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
staging/digest-7: eligible
production/digest-7: missing-evidence
staging/digest-8: artifact-mismatch
```

The same evidence is insufficient for production and cannot transfer to
another artifact even in staging.

## Prove It

Tests verify staging eligibility, both sides of production approval, both
builder and recipe identity, exact subject binding, and a denied unknown
environment.

## Use It

Generate provenance and inventory in the protected build, then verify
them at deployment admission. Record artifact identity, policy version,
environment, and decision for audit (Phases 10 and 13). Use independent
review for production approvals, and test revocation and evidence service
outages without silently weakening admission.

## Exercises

1. Add expiry for scan evidence and test the exact deadline.
2. Model independent builder and approver signer sets.
3. Explain how to handle a revoked rollback artifact.

## What This Does Not Protect

The lab does not verify signatures, build artifacts, scan vulnerabilities,
or deploy software. An authenticated build can still contain defects, and
the gate cannot protect a deployment path that does not use it.
