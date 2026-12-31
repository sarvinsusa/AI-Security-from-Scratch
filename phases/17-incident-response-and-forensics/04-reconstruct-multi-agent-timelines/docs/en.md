# Reconstruct Multi-Agent Timelines

## The Problem

During `INC-42`, the retrieval worker's timestamp is three ticks earlier
than the gateway event that triggered it. Sorting by timestamp would put
the child first. Independent clocks, batching, retries, and event lag can
all reorder entries.

## The Concept

Use authenticated causality links from the orchestrator and participating
services. An event depends on one or more predecessor events; a fan-in
can have several parents. Topological order respects those links while
leaving unproven relative order unspecified.

**Deep dive: layering is not real-time overlap.** A layer consists of all
events ready after the previous layers are removed. Sorting within it
only stabilizes the report; it does not imply precedence. Events in
different layers also need not have a causal relation to each other unless
a path exists between them. Preserve clock readings with provenance for
latency or drift analysis, but do not let a plausible timestamp fabricate
a missing link. Scope IDs to an incident trace and use event IDs, not
human-readable worker names, as vertices. Track unresolved parents rather
than silently inserting empty evidence.

## Build It

Build an ID-to-parent map and reject duplicates or unknown parents.
`graphlib.TopologicalSorter` releases ready events and detects cycles.
Consume a whole ready set before requesting the next; sort it for a stable
display. Apart from sorting ready sets, graph work scales with vertices
plus links.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
layer 1: gateway
layer 2: policy, retrieval
layer 3: reply
```

Retrieval follows the gateway despite its earlier wall-clock reading.
The reply waits for both the policy and retrieval predecessors.

## Prove It

Tests cover skewed clocks, fan-out and fan-in, missing links, duplicate
IDs, and a cycle that cannot represent the observed causal history.

## Use It

Join normalized Phase 16 records by verified trace and parent IDs.
Preserve both event and ingest timestamps. Retain references to source
exhibits and report unresolved links outside the verified timeline.

## Exercises

1. Add an independent notification event and identify which relationships remain unknown.
2. Describe an identity scheme for retries and parent links.
3. Compare wall-clock and causal views without editing source timestamps.

## What This Does Not Protect

The lab assumes authentic linkage within one trace. It cannot infer
missing events, diagnose clock drift, or confirm that an outbound effect
actually happened.
