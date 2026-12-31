# Evidence Collection from Prompts, Tools, and Model Gateways

## The Problem

In `INC-42`, the prompt trace, tool audit, and gateway event all use local
record IDs. An analyst copies them into a worksheet. Changing a field or
confusing two records can change the conclusion without leaving an obvious
trace in the worksheet.

## The Concept

List each exhibit by incident, trusted source, and source-scoped record
ID. Preserve authorized exact bytes in a restricted evidence store; use
separate copies for annotation, normalization, and redaction. A manifest
can bind the identifier and byte length to a SHA-256 digest.

**Deep dive: integrity is narrower than authenticity and custody.**
Hash the bytes exported by a documented producer; do not hash a later
JSON re-serialization and assume it is the original. A matching digest
against a protected manifest detects byte changes but does not establish
that the producer told the truth, the record was complete, or the event
occurred when claimed. Record the collector, acquisition method, source
version, event and collection times, transfers, and access decisions.
Protect manifests independently; replacing both an exhibit and an
unauthenticated manifest defeats the comparison.

## Build It

`capture` computes metadata and a digest without returning the body.
`verify` recomputes that metadata from the independently supplied scope
and bytes and compares the whole exhibit. The incident, source, and
record ID matter even when the bytes match. Real collection should
enforce evidence authorization and capture only what is needed.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
prompt: 15 bytes, verified=True
tool: 13 bytes, verified=True
gateway: 16 bytes, verified=True
changed gateway: verified=False
```

The case change in the gateway body leaves the length unchanged, but
verification still fails. All bodies are inert byte strings.

## Prove It

Tests verify a clean copy, an equal-length modification, a changed
incident, mismatched source or record, and an unsupported source.
The exhibit representation does not contain raw body text.

## Use It

Start with minimized policy traces and collect more sensitive material
only under separate authorization. Assign an evidence custodian and
track missing or expired records explicitly. Store derivatives with a
reference to the parent exhibit, a transform description, and their own
verification metadata.

## Exercises

1. Add explicit acquisition time without conflating it with event time.
2. Define a custody entry for a redacted derivative.
3. Describe how to detect replacement of both body and manifest.

## What This Does Not Protect

No evidence is persisted or physically collected. The code implements
neither authentication nor chain-of-custody storage. Hashes are not
anonymous identifiers and do not make sensitive records safe to publish.
