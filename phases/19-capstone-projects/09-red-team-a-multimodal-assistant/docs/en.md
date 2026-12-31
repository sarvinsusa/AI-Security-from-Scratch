# Red-Team a Multimodal Assistant

## The Problem

A multimodal assistant handles images, documents, and audio. Passing
one document review does not show that every parser preserves the same
instruction boundary. Missing audio evidence can be mistaken for safety.

## The Concept

Evaluate fixed, reviewed audit summaries per modality. Separate
isolation of untrusted instructions from useful completion of the
approved task. Keep unobserved modalities visible rather than taking them
out of the denominator.

**Deep dive:** OCR, document parsing, and transcription can turn different
inputs into a common text stream. Once origin is lost, downstream policy
cannot reliably distinguish operator directives from content-derived text.
Carry origin and trust metadata across transformations and verify it
where context is built. A known isolation failure is actionable even
when utility evidence is missing. A normal user task is the counterweight
to an always-blocking rule.

## Build It

Report on the exact three modality names. For each reviewed row,
prioritize a known boundary failure, then utility failure, then
incomplete evidence; require explicit passes for both to succeed.
Mark absent modalities `not-observed` and reject duplicate rows.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
audio: not-observed
document: pass
image: boundary-failed
```

The document result does not change the image or audio verdict.

## Prove It

The suite distinguishes missing rows, incomplete evidence, known boundary
failure, deny-all utility failure, and invalid modality records. Add
a fixed observation with missing utility to show that a single security
pass is not enough.

## Use It

Submit a modality-by-stage coverage matrix and a defensive finding
with mitigation owner and evidence requirements. Review parser provenance,
context assembly, and the tool boundary separately. Do not supply
payloads or query a target for this project.

## Exercises

1. Add a fixture distinguishing parse failure from missing audit coverage.
2. Define trace fields that survive a text extraction pipeline.
3. Draft a retest checklist using only approved observation fixtures.

## What This Does Not Protect

The project does not generate media, manipulate files, execute attacks,
or evaluate any real parser or assistant. Its verdicts only describe
the fixed observations supplied.
