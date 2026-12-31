# SIEM and Audit-Event Normalization

## The Problem

A model gateway logs seconds and a tool executor logs milliseconds.
Both reuse local event IDs. Joining by bare ID or reading both numeric
fields as milliseconds produces incorrect alert windows and collisions.

## The Concept

A SIEM adapter maps source-specific, versioned events into a narrow
schema with explicit units and categories. Keep source identity, event
identity, tenant scope, event time, and decision. Choose the adapter from
authenticated producer metadata, not a source claim in a user payload.

**Deep dive: distinguish event, ingest, and schema time.** Event time
describes when the producer observed the decision; ingest time helps
diagnose delivery lag and late data. Convert units before comparison,
bound representable range, and do not guess time units from magnitude.
Deduplicate within a real producer and tenant namespace. A schema version
alone is not a globally unique producer identity; distributed emitters
need an additional stable origin or globally unique IDs. Keep unmapped
enum values and malformed records out of the normal event stream.

## Build It

`normalize` allowlists exact fields for each fixture version. It accepts
bounded ASCII identifiers, signed-64-bit nonnegative output timestamps,
and explicit source outcomes; Python booleans do not qualify as integer
timestamps. Emit only the normalized `Audit` fields.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
gateway-v1/evt-1: blue 12000ms deny
tool-v1/evt-1: blue 12501ms allow
```

The local ID repeats, but the source labels differ. The normalized
times are 501 milliseconds apart.

## Prove It

Tests verify both producer mappings, exact field rejection, unmapped
decisions, and bounds on timestamps and identifiers.

## Use It

Version schema migrations and test representative records before rolling
them out. Publish normalization failures as bounded metrics with source
and reason. Prevent raw prompts, credentials, and untrusted free text from
entering diagnostic output; an identifier syntax limit is not a privacy scrub.

## Exercises

1. Add a schema version with a separately documented outcome mapping.
2. Design a deduplication key for two instances of one source.
3. Set an alert when normalization failure rate rises after deployment.

## What This Does Not Protect

This lab authenticates no producer and sends no data to any SIEM.
It does not handle transport retries, clock skew, durable storage,
retention, or distributed event ordering.
