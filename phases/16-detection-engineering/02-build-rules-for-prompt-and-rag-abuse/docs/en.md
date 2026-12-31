# Build Rules for Prompt and RAG Abuse

## The Problem

A keyword in a prompt, a guardrail blocking a document instruction, and
an out-of-scope document reaching context are different observations.
Combining them into one alert makes it hard to tell whether a preventive
control worked or a data boundary failed.

## The Concept

Instrument three separate stages: the trusted parser or policy classifies
instruction origin, the retrieval layer determines resource scope, and the
context assembler records what it actually admits. Observe decisions from
the component that owns them, not from an assertion inside model output
or a retrieved document. See Phase 05 for retrieval isolation and Phase
12 for guardrail traces.

**Deep dive: attempts and control failures require different response.**
A blocked document instruction shows the preventive path recorded a denial;
an out-of-scope admission indicates a potential confidentiality incident.
Retrieval candidates that are filtered before context do not meet the
second predicate. When joining events from different components, bind them
to the same tenant, trace, and context-assembly revision; otherwise a
filter decision from one request can be paired with another request's
admission. Missing telemetry needs its own coverage signal.

## Build It

`detect` evaluates two independent predicates on a normalized fixture.
`DOCUMENT_INSTRUCTION_BLOCKED` requires document origin and a policy block.
`CROSS_SCOPE_CONTEXT` requires both an out-of-scope candidate and actual
context admission. Reject unknown categories rather than treating them as
normal. The flags model facts already established by trusted producers.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
normal context: no rule
quarantined instruction: DOCUMENT_INSTRUCTION_BLOCKED
out-of-scope context: CROSS_SCOPE_CONTEXT
```

The two fired rules separate quarantine evidence from a boundary violation.

## Prove It

Tests check ordinary context, a blocked user instruction, a blocked
document instruction, out-of-scope selection with and without admission,
and unknown telemetry.

## Use It

Give each rule a condition, owner, and linked response. Aggregate prevented
signals for review while escalating confirmed scope failures. Store bounded
reason codes and opaque references; avoid raw prompts and documents.

## Exercises

1. Add a separate telemetry-gap fixture for unknown admission.
2. Show that a denied tool effect is not proof of context isolation.
3. Define evidence that correlates retrieval and context assembly.

## What This Does Not Protect

The lab does not inspect text, classify abuse, or prevent a prompt from
reaching a model. A trustworthy trace and upstream access controls are
preconditions; no alert is not proof of safety.
