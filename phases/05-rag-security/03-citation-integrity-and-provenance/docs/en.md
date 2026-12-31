# Citation Integrity and Provenance

## The Problem

A generated answer can include a plausible-looking source link that was never
retrieved, a quote altered from its source, or a valid quote from an old
version. A citation that merely names a document is not evidence that the
answer came from the document or that the caller was allowed to retrieve it.

## The Concept

A citation is a claim about a specific retrieval event. Bind it to:

- the chunk ID and source ID;
- the source version and a digest of the exact chunk text;
- a short quote that is actually present in that chunk; and
- the server-controlled request and authorization scope used for retrieval.

The application must first obtain retrieved chunks from an authorization-aware
retriever, then validate model-proposed citations against that exact result.
Never let the model provide or override the request identity, tenant, group
membership, source digest, or trusted version. The lab carries request and
scope IDs alongside retrieval records and rejects mismatch, stale version,
unretrieved chunk, altered digest, fabricated quote, duplicate citation, and
oversized quote.

The validated citation can establish **provenance**: a quote matches a chunk
that this request retrieved. It cannot establish that the source is truthful,
that the quote entails every sentence in the answer, or that a citation
supports a causal or numerical conclusion. Those require separate evidence
quality and claim-support evaluation.

## Build It

Require an exact source and version before binding the quoted evidence.

## Hands-On Lab

Predict whether a citation survives a stale source version even if its
text looks plausible. Run locally from this lesson directory:

```bash
python3 code/main.py
```

Expect `Citation accepted: True` for the current source and
`source_version_mismatch` for the stale case.

The demo validates one quote from a synthetic support policy and rejects a
citation that claims a stale version. `content_sha256` is computed from the
chunk's exact UTF-8 bytes, not from a normalized or displayed rendering.

The validator returns accepted citations and bounded error codes. Its caller
should fail closed for unsupported citation claims: do not present a rejected
citation as verified. Whether to suppress the whole answer, remove only an
unsupported claim, or send it for human review is a product policy; this lab
does not guess at that decision.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

The tests cover exact quote acceptance, quote fabrication, digest and version
tampering, cross-request/scope retrieval, duplicate citations, malformed
objects, and quote-size limits.

## Use It

Keep retrieval provenance as server-side structured data. Generate display
links only from validated source IDs and versions; do not render arbitrary
model-supplied URLs. Bind the citation check to the authorization decision
that produced the retrieved chunks, and re-check permissions when serving
source previews. If chunking, OCR, normalization, or redaction changes text,
define precisely which representation is hashed and make that representation
available to the verifier.

For stronger auditability, store immutable source versions and record
retrieval IDs, chunk digests, model/prompt version, and citation validation
outcome under a privacy-aware retention policy. Limit quoted text and avoid
logging whole sensitive chunks by default.

## Exercises

1. Make a citation contain the correct quote from a chunk retrieved for a
   different tenant; ensure the current request rejects it.
2. Add a source URL to the citation schema but derive the URL from a trusted
   server mapping keyed by source ID.
3. Add a claim-to-citation map and a separate human-labeled entailment check.
   Keep provenance validity and semantic support as separate fields.

## What This Does Not Protect

String containment is not semantic entailment. A valid source can be stale,
wrong, biased, maliciously authored, or selectively quoted. Citation checks
do not establish authorization on their own; the retrieval result and
request-scope identity must come from trusted application code. This lab
doesn't implement a real vector store, identity provider, immutable archive,
or model-based claim evaluator. Lesson 01 covers retrieval authorization;
lesson 06 covers stale/deleted content.
