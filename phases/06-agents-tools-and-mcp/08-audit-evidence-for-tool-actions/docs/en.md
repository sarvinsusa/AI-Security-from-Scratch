# Audit Evidence for Agent Tool Actions

> Record the minimum evidence needed to explain a tool decision without turning the audit log into a prompt archive.

## The Problem

When an agent action is questioned, teams need to know which authenticated
principal requested it, what tool/action/resource were involved, whether
policy allowed it, whether approval was referenced, and what outcome occurred.
“The model did it” is not enough to reconstruct the control path.

The opposite extreme—storing every prompt, retrieved document, credential,
and tool response—creates a second sensitive-data store. Large free-form
records increase breach impact, complicate retention, and make audit systems
an attractive place to search for secrets.

## The Concept

Design evidence around the **decision and action**, not a transcript. The lab
requires exactly eight bounded string fields: event time, principal, tool,
action, stable resource ID, allow/deny decision, opaque approval ID, and result
code. Prompt text and arbitrary extra fields are rejected. Each record is
canonicalized as sorted compact JSON and hashed together with its sequence
number and prior record hash.

The chain provides order and tamper evidence:

`record_hash = SHA256(canonical(sequence, evidence, previous_hash))`

Verification starts from a known genesis hash, checks consecutive sequence
numbers and prior-hash links, and recomputes every digest. Any modification
to a record or link breaks verification. But a hash chain is not a signature:
an attacker able to rewrite the complete file can recompute every later hash.
An external anchor or append-only service is needed to detect whole-ledger
replacement.

## Build It

`AuditLedger.append` validates the exact schema, field types/lengths, decision
enum, total encoded record bytes, and event count before storing anything.
It then appends the next sequence. `verify` recalculates from genesis instead
of trusting stored hashes. These bounds protect this process from accidental
unbounded growth; they do not enforce database retention or access controls.

The `approval_id` is only a reference to a separate receipt record, never the
receipt secret itself. Principal and resource identifiers must be generated
from trusted application context. Hashing arbitrary prompt text would not
make it safe to retain.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
2 bounded records; chain valid: True
Only structured action metadata is retained; prompts and secrets are omitted.
```

The demo writes one allowed read and one denied refund decision. It does not
store prompt or model-response text.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests -v
```

Seven tests cover valid chaining, evidence tampering, prompt/extra-field
rejection, record-byte and event-count limits, invalid decisions, and
non-positive ledger limits.

## Use It

Generate event time, principal, tenant, request, resource, and policy version
from trusted server context. Use a stable decision ID to correlate policy
evaluation, approval consumption, dispatch, and result without logging the
entire request body. Protect writer credentials; separate append, read,
export, retention, and deletion roles.

For stronger assurance, store records in a durable append-only system, anchor
signed chain heads in a separate trust domain, monitor sequence gaps, and
define retention and legal-hold behavior. Apply redaction before serialization
and use keyed pseudonyms when stable identifiers are necessary but direct
identification is not. Minimize who can query audit records and record access
to the audit system itself.

## Exercises

1. Add tenant and policy-version fields and validate them against trusted
   identity/policy context.
2. Sign and externally anchor a chain head; test whole-ledger replacement.
3. Define a retention policy and record deletion evidence without keeping the
   deleted sensitive content.

## What This Does Not Protect

The in-memory sample is not durable, authenticated, confidential, or
distributed. A hash chain alone cannot prove who created an event, prevent
whole-log replacement, or establish that a recorded decision was correct.
Timestamps, identities, and outcomes are trusted inputs in this exercise.
Production audit systems need controlled writers, external trust anchors,
privacy review, and independent authorization tests.
