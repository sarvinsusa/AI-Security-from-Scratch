# Request-Bound Approvals

## The Problem

A generic “Allow tool use?” prompt is not a security approval. Between review
and dispatch, an attacker or bug may change the amount, resource, tenant, or
tool. A receipt may also be replayed, used by another principal, or accepted
after the approval expires. The approver must authorize the same operation
that the dispatcher will execute.

## The Concept

The application canonicalizes the complete call and hashes it. The receipt
binds that digest to the approver identity, a unique nonce, and an expiry; an
HMAC authenticates those fields using an application-owned key.

Verification has two phases:

1. **Validate:** check expiry, exact call digest, and signature.
2. **Consume:** atomically claim the nonce before dispatch.

The order matters. An invalid request must not consume a valid receipt and
turn a later legitimate attempt into a denial. In a single process, a set can
demonstrate one-time use. Across concurrent workers, the consume operation
must use a shared atomic primitive. `ApprovalStore` uses SQLite's unique
primary key so two database connections cannot both consume the same nonce.

The signature is not encryption: the call hash and receipt metadata are not
secret. HMAC proves that a party with the key created the signature; it does
not prove that the human understood the prompt or that the key is protected.

## Build It

`code/main.py` defines immutable `Call` and `Approval` records. The canonical
JSON serializes all call fields with sorted keys and compact separators, then
SHA-256 hashes the bytes. HMAC-SHA-256 signs the call digest, approver, nonce,
and expiry. `hmac.compare_digest` avoids an ordinary early-exit string
comparison for signature verification.

The verifier checks `expires_at <= now` as expired, so a receipt is invalid at
its exact expiry instant. `ApprovalStore.consume` validates before the
`INSERT OR IGNORE`, commits the nonce claim, and denies when another worker
already inserted it. A production database should use transaction semantics
appropriate to its concurrency and durability requirements.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
exact call: True
changed approval denied: approval does not match call
```

The first decision consumes a receipt for a synthetic $50 refund. The second
tries to use that receipt for a changed amount. The demonstration uses the
original receipt—not a newly signed receipt—so the changed body fails the
digest binding.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Eight tests cover one-time use, changed bodies, identity-field binding,
expiry, forged signatures, canonical serialization, cross-connection replay,
and preserving a valid receipt after an invalid attempt.

## Use It

Bind every input that can change the effect: authenticated user, tenant,
tool/server identity, action, resource, exact request body or its digest,
idempotency key, and any policy version relevant to the decision. The
approval UI should render these same canonical fields—not a summary that
omits consequential values. Dispatch must verify and consume immediately
before the side effect, with no mutable gap between approval and execution.

Load HMAC keys from a secret manager, support rotation with key identifiers,
use a trusted server clock, and share a durable nonce store across workers.
Define nonce retention at least through the maximum receipt lifetime and
account for retries and regional consistency. Use a typed denial reason and
audit reference rather than logging the signing key or full sensitive body.

## Exercises

1. Bind a resource owner and policy version; show that an approval cannot be
   redirected to a different owner or policy.
2. Add bounded clock skew and prove it does not extend the expiry without
   limit.
3. Design a multi-region nonce claim protocol and explain how a network
   partition affects availability versus replay safety.

## What This Does Not Protect

Cryptography cannot make a misleading approval screen understandable or
prevent a compromised approver account from authorizing abuse. The in-memory
set is not safe across processes; the SQLite example is local to one database
file and is not a multi-region design. Key compromise permits forged receipts.
Approval is one control in addition to the firewall, resource authorization,
and idempotency—not a replacement for them.
