# Safe Plugin and Connector Installation

## The Problem

A report connector can run code and call external services. A trusted name
does not guarantee a particular artifact or least-privilege configuration.
Approval for an earlier build must not automatically extend to new bytes
or added permissions.

## The Concept

Separate package authenticity, artifact integrity, and authorization.
Authenticity ties metadata to a trusted publisher or review process.
Integrity compares actual bytes with the digest in independently trusted
metadata. Authorization restricts what the installed connector can do.
Even authenticated code can behave outside the operator's intent.

**Deep dive: match the reviewed artifact and enforce capabilities below
it.** Hash the exact immutable bytes selected for installation, including
platform or dependency differences where relevant. Never derive an
approval from the candidate being evaluated. The demo constructs its
approval from a fixed known fixture solely to make the exercise reproducible.
A capability list is not isolation: use an executor or broker that actually
restricts external effects. Hold tokens outside the connector where feasible,
and scope actions and resources independently. Disable connector upgrades
that would change reviewed bytes or expand authority without review.

## Build It

`Approval` binds identity, SHA-256 digest, and allowed capabilities. Check
identity first, compare the digest of inert bytes, then require
`requested <= approval.capabilities`. The function never imports or installs
the package. A pass is eligibility for the installation pipeline, not
authorization for arbitrary runtime actions.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
reviewed: eligible
changed package: digest-mismatch
expanded capabilities: capability-denied
```

Changing only the bytes or only the requested authority independently
invalidates eligibility.

## Prove It

Tests check narrowed and empty permission sets, wrong identity, differing
bytes, and additional authority. Identical bytes for a different plugin
do not carry over the original approval.

## Use It

Apply Phase 10 provenance and pinning at acquisition, then verify exact
digests and permissions before loading. Separate install from execution.
Inventory deployed connector versions and grants, and arrange to revoke
both runtime permissions and outstanding credentials when offboarding.

## Exercises

1. Add an independently approved connector for a distinct resource.
2. Model expiration of approval or revocation of a known version.
3. Describe how to prevent a package swap between review and load.

## What This Does Not Protect

A digest does not prove publisher identity or code safety. The lab does not
validate signatures, inspect packages, resolve dependencies, control
runtime effects, or handle connector-specific data retention.
