# Poisoned Documents and Retrieval-Time Canaries

## The Problem

RAG security does not end at access control. A document can be malicious even
when its reader is authorized to see it: an attacker may contribute content to
a connected knowledge source, exploit a compromised publisher, or cause a
trusted source to be edited. The retrieved text can then steer an LLM, distort
answers, or request actions outside the user's intent.

There are two different questions:

1. **Was this exact content approved by an expected publisher?**
2. **Is the approved content safe and relevant for this request?**

Publisher allowlists and content hashes help with the first question. They do
not prove that a publisher is uncompromised, that its review was correct, or
that a document's claims are true. A hash is an integrity comparison against
an independently trusted snapshot; hashing whatever just arrived proves
nothing.

## The Concept

This lab keeps a tiny approved snapshot in code and loads a local JSON batch.
Ingestion checks the publisher, document identity, and SHA-256 digest before
accepting content. Unknown publishers and modified content are quarantined
with bounded reason codes. It also includes a synthetic decoy document with a
unique canary token. If retrieval touches that document, the canary monitor
alerts and the document is withheld from answer context.

Canaries are **detection signals**, not filters or proof that poisoning did
not occur. They can be missed if a chunk is never retrieved, transformed, or
split from its marker. A canary hit may also be a legitimate test or an
operator's own query. Treat it as an investigation event, avoid recording the
marker itself in broad logs, and do not infer attacker identity from the hit.

## Build It

Use a reviewed ingestion snapshot and a separate gate at context assembly.

## Hands-On Lab

Predict whether an alert necessarily means a canary entered context.
Run locally from this lesson directory:

```bash
python3 code/main.py
```

Expect `accepted=2 quarantined=2` and `Canary documents passed to answer context: 0`.

The corpus is fixed and synthetic. The demo accepts two snapshot-matching
documents, quarantines an unapproved publisher and a modified policy, then
retrieves a decoy to show the alert and context gate. It uses lexical overlap
instead of a model or vector database so the trust checks are inspectable.

Important properties:

- The expected digest comes from a code-reviewed snapshot, not the incoming
  record.
- The batch parser rejects extra/missing fields, duplicate IDs, empty values,
  unsupported schema versions, and oversized text.
- Retrieval monitoring removes known canary documents before any answer
  context is assembled.
- A separate output check catches the exact synthetic marker if it appears in
  a candidate answer; production canaries should be high entropy and
  environment-specific.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests cover allowed snapshot content, source rejection, digest mismatch,
canary-triggered context removal, output leakage detection, and malformed
inputs. These are local toy controls; they do not train or evaluate a real
model's resistance to prompt injection.

## Use It

In a real ingestion path, preserve publisher identity and version as
server-controlled metadata. Verify a signature or digest against a separately
managed trust root where appropriate; keep the manifest update and document
publication auditable. Quarantine changed documents until a review process
approves the new version. Parse files in isolated, resource-bounded workers
and apply malware/content scanning appropriate to the file types you accept.

Treat retrieved text as untrusted data even after provenance checks. Keep
authorization outside the model, delimit retrieved material, scope tools to
the user's request, and require independent authorization for consequential
actions. Record canary alerts with document ID, index/version, request
correlation ID, and time—only the minimum data needed to investigate.

## Exercises

1. Add a signed publisher/version tuple to the approved snapshot and reject a
   stale signature.
2. Add a second canary for a separate index and show that an alert identifies
   the index without writing the canary value to logs.
3. Simulate a compromised but approved publisher that produces a malicious
   *new, correctly approved* snapshot. Explain why digest verification alone
   accepts it and design the human review or multi-party approval step needed
   before changing the manifest.

## What This Does Not Protect

A correct digest only proves equality to a particular snapshot. It does not
prove that the content is benign, current, truthful, or safe to show a
particular user. Canaries can be missed, cause false alarms, or leak if they
are guessable or reused. This lab has no real embeddings, parser, model,
signatures, tenant ACLs, or production logging. Continue with lesson 03 for
citation binding and lesson 04 for tenant boundaries.
