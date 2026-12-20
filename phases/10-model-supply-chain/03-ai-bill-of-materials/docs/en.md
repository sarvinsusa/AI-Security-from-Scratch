# AI Bill of Materials

## The Problem

A model release is more than a weight file. It may depend on tokenizers,
datasets, adapters, base models, runtime packages, evaluation code, and
licenses. An incomplete inventory slows incident response and makes it hard
to tell which models are affected when a dependency or dataset is withdrawn.

## The Concept

An AI bill of materials (AI-BOM) records components and relationships:
stable component ID, name, version, type, supplier, license, content digest,
and dependencies. This small example uses a deterministic JSON-like
structure. Digests bind inventory entries to bytes; dependency edges describe
composition. Neither fact proves an artifact is trusted or legally usable.

Standard BOM formats such as SPDX and CycloneDX provide richer schemas and
interoperability. A production inventory should preserve source identifiers,
hash algorithms, build context, model lineage, dataset snapshots, and
relationships without silently collapsing two versions into one name.

## Build It

`build_bom` validates unique IDs, required metadata, dependency references,
self-edges, and immutable input bytes. It calculates SHA-256 from the exact
fixture bytes and emits no raw component payload. The synthetic fixture
includes model weights, a tokenizer, and a dataset so non-code assets are
visible in the inventory.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
model: risk-model@1.2 sha256=42d789bffbaa
tokenizer: wordpiece-vocab@3 sha256=a6e5928544f0
dataset: risk-fixture@2026-01 sha256=5cc590aa15e9
```

The abbreviated digest is for display; preserve and compare the full
digest in a release record. The BOM does not contain the synthetic weights
or dataset content.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover AI
component kinds, dependency links, duplicate and unresolved IDs, changed
content, and malformed component metadata.

## Use It

Generate the BOM from the build pipeline and bind it to the signed release
manifest. Preserve transitive dependencies, base-model and adapter links,
training and evaluation data lineage, and license evidence. Reconcile
declared content against shipped files and scan the inventory for newly
vulnerable components when advisories arrive. Use a standard schema and
versioned policy for organization-wide exchange.

## Exercises

1. Add an adapter and its base-model edge.
2. Add a declared dependency and test a missing transitive component.
3. Propose how to represent unknown license or supplier data without
   silently treating it as approved.

## What This Does Not Protect

The lab's compact inventory is not a complete SPDX/CycloneDX document.
Hashes establish byte identity, not supplier honesty, provenance, safety,
license compliance, or completeness. The BOM can be forged unless it is
generated and authenticated by a trusted release process.
