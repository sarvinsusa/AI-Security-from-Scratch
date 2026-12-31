# Build a Privacy-Preserving Model Gateway

## The Problem

Two workflows share one source record. A classifier needs a reviewed
summary, while a count only needs a category. Sending the entire record
to either model unnecessarily copies account metadata.

## The Concept

Authorize the pair `(purpose, provider)` before building an outbound
schema. Use a positive field allowlist and project from an approved
input representation, not a copy of the original with a few keys deleted.

**Deep dive:** Field allowlists limit structure, not semantic content.
A field named `summary` may still contain personal information; the
gateway must know how the approved representation was produced. Narrow
structured categories further using an enum where possible. Consider
request logs, caches, prompt retries, vendor retention, and response
logging as additional data flows. Keep provider selection in trusted
configuration and require explicit review when purpose or destination
changes.

## Build It

`prepare` selects only purpose-approved fields, requires a category, and
rejects blank or oversized selected values. The synthetic input fields are
already considered suitable for their selected purpose. No network request
is constructed or sent.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
classify: category, summary
count: category
```

Neither view includes the account ID. The demo prints field names only.

## Prove It

Tests cover exact projections, a narrower purpose, an unapproved
purpose/provider pair, required input, and invalid selected values.
Add a test proving omitted private fields cannot change the selected view.

## Use It

Submit a data flow table showing origin, purpose, destination, fields,
logging, and retention. Review the Phase 09 minimization and Phase 13
vendor decision together. Grade on least disclosure, fail-closed routing,
and clear acknowledgment of residual content risk.

## Exercises

1. Replace free-form categories with a reviewed enum.
2. Define provider policy versioning and expiry.
3. Design separate response, retry, and cache data boundaries.

## What This Does Not Protect

No PII scanner, anonymization, differential privacy, encryption, or
provider compliance is implemented. Passing field checks does not make
arbitrary text safe to transmit.
