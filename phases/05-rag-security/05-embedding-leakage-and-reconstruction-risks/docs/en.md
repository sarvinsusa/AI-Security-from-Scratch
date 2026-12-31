# Embedding Leakage and Reconstruction Risks

## The Problem

An embedding is a numerical representation, not an anonymization boundary.
Vectors, similarity scores, nearest-neighbor IDs, timing, and error behavior
can all reveal information about stored records. Exposing a cross-tenant
score endpoint can let a caller test whether a candidate resembles something
in a private corpus, even when the response never includes source text.

Vector inversion and reconstruction are separate risks: depending on the
model, data, and auxiliary knowledge, an attacker may infer attributes or
approximate source content from vectors. Phase 01's embedding lesson already
builds a toy inversion example; this lesson focuses on **exposure surfaces,
membership signals, and access controls around vector operations**, not on
repeating that reconstruction lab.

## The Concept

The lab uses only three fixed synthetic vectors. Its deliberately unsafe
`exposed_scores` method returns raw cosine scores and identifiers across
tenants. A threshold-based membership guess shows how a score can become a
signal. The safer `search` method filters by a trusted principal's tenant and
groups before scoring and returns only authorized document IDs, not raw
vectors or scores.

This tiny threshold model is not a realistic attack benchmark. Similarity
scores can produce false positives and false negatives; distributions depend
on the embedding model, corpus, query access, and threshold. The lesson is
that scores are data with confidentiality implications, not that any one
threshold reliably identifies membership.

## Build It

Check tenant scope before returning any representation of a result, including
scores and identifiers.

## Hands-On Lab

Predict whether an ID filter by itself protects a separate score endpoint.
Run locally from this lesson directory:

```bash
python3 code/main.py
```

Expect a raw score in the deliberately unscoped comparison and `()` for
the unauthorized tenant's scoped result.

The program shows an unscoped score leak, a synthetic membership guess, and an
empty result for an unauthorized tenant. No model is downloaded and no
external data is queried.

The cosine helper also validates dimension, finite values, and zero vectors.
These checks prevent malformed numeric input from quietly becoming a
misleading comparison. Real embedding systems must additionally consider
model/version mismatch, normalization conventions, quantization, and
numerical precision.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests demonstrate the score-based signal using synthetic records, enforce
tenant and group filtering, and reject malformed vectors and identity/limit
inputs. They do not measure privacy leakage from any real embedding model.

## Use It

Threat-model every surface that accepts a vector or returns a score:
embedding APIs, vector search, rerankers, debug endpoints, analytics,
telemetry, exports, backups, and support tooling. Apply tenant and document
authorization before ranking. Avoid returning raw vectors, high precision
scores, internal IDs, or match counts unless the caller needs them. Use
consistent access-control checks for exact lookup, approximate search,
similarity probes, and bulk export.

Rate-limit and monitor repeated probing, but do not treat rate limits or score
rounding as substitutes for authorization. Restrict model and corpus access,
minimize sensitive source text before embedding, scope logs and retention,
and evaluate privacy risk with representative synthetic or explicitly
authorized datasets. Differential privacy or output perturbation may help in
specific statistical settings, but naive noise can break retrieval quality
without providing a formal guarantee.

## Exercises

1. Change the safe API to return rounded scores only for authorized matches.
   Explain which residual information still leaks.
2. Create a synthetic probe suite with known members and non-members. Measure
   false positive/negative rates across several thresholds rather than
   reporting accuracy alone.
3. Inventory vector-derived outputs in a real architecture: query embeddings,
   top-k IDs, scores, timing, logs, exports, and backups. For each, name the
   principal allowed to observe it and the data retention period.

## What This Does Not Protect

This lab's low-dimensional vectors and threshold are illustrative, not a
claim that real records can be identified with the same method. It does not
implement membership attacks against a third-party service, reconstruct real
text, or assess differential privacy. Authorization reduces exposure but
doesn't make an authorized user's output harmless. Treat embeddings and
similarity outputs according to the sensitivity of the source data. Continue
with lesson 06 for deletion across original and derived representations.
