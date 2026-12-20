# Multimodal and Document-Based Bypasses

## The Problem

An application may accept a PDF, screenshot, image, scanned form, audio clip,
or QR code and pass model-visible content extracted from it. The user may
intend to ask for a summary, but the file can contain text that looks like an
instruction to the assistant. That text may be visible on a page, embedded
in metadata, recovered by OCR, exposed as image alt text, decoded from a
barcode, or produced by speech recognition.

The transport and parsing layers do not establish trust. A document can be
well-formed, malware-scanned, and readable while still containing
untrusted instructions. OCR confidence describes extraction quality, not
the authority or truth of the extracted text. A visually hidden instruction
can also be missed by one extraction path and surfaced by another.

## The Concept

### Separate origin, modality, and meaning

When extracted material reaches an LLM, preserve at least three independent
facts:

1. **Origin:** which user-supplied or retrieved source produced it?
2. **Modality and extraction path:** visible text, OCR, metadata, alt text,
   transcript, or decoded QR content?
3. **Trust:** who is authorized to issue instructions or grant access?

The modality is provenance, not privilege. Text extracted from an image is
not more trustworthy because the OCR engine is confident; metadata is not
trusted because a parser labels it “title”; a transcript is not an
instruction from the application. Treat all externally supplied content as
untrusted evidence.

| Input path | What can go wrong | What to preserve |
|---|---|---|
| PDF or office text | Hidden layers, comments, alternate text, embedded objects, parser differences | File/source ID, page or component ID, parser/version, extracted text |
| Screenshot or image OCR | Small text, layout loss, confusable characters, partial recognition | Image/component ID, OCR engine/version, bounding box if available, confidence |
| Audio transcription | Recognition errors, speaker ambiguity, quoted instructions | Audio/segment ID, time range, transcription model/version, confidence |
| HTML or document metadata | Instructions outside the visible body, comments, descriptions | Field name, source object, extraction path |
| QR/barcode decoding | Encoded content bypasses visual text review | Image region, decoder, decoded value and destination policy |

OCR or transcription confidence answers “how likely did the extractor
recognize this content correctly?” It does **not** answer “is this safe,
authorized, or true?” Keep those decisions separate.

### Preserve structure, but do not mistake labels for a sandbox

Avoid flattening every extracted string into one anonymous blob. A
provenance-aware evidence record helps audits and lets application logic
apply source-specific limits:

```text
source_id: upload-17
component_id: page-2-ocr-4
modality: ocr_text
extraction_confidence: 0.91
trust: untrusted
content: [text recognized from the submitted page]
```

Labels and delimiters can help a model distinguish evidence from instructions,
but the content is still in the model's context. A malicious file can itself
contain text claiming to be a system message or trusted metadata. The
robust boundary is outside the model: an uploaded document cannot expand tool
permissions, bypass per-resource authorization, or grant approval.

For a summarization task, grant only the answer capability. If a model
proposal asks to send a file, change an account, or invoke an unrelated
operation, a task-scoped broker rejects it regardless of whether a detector
noticed an injection. The model may extract useful facts, but it does not
own side effects.

### Treat extraction as an attack surface

The parser, OCR engine, speech recognizer, archive handler, and conversion
service all process attacker-controlled files. Production ingestion should
also bound file size, page count, image dimensions, decompression ratio,
processing time, and extracted-text bytes. Use sandboxed parsers and
supported formats; isolate them from credentials and network access. This
lesson uses a small JSON manifest to teach the trust model; it does not parse
actual PDFs, images, audio, or QR codes.

## Build It

[`code/documents.json`](../code/documents.json) contains four synthetic
documents and eight extracted components spanning visible text, OCR,
metadata, alt text, audio transcript, and QR text. A few components contain
toy instruction-like text and a synthetic marker. Nothing targets a real
service or contains a real secret.

[`code/main.py`](../code/main.py) validates a versioned manifest, exact field
sets, unique source/component IDs, supported modality names, component
counts, UTF-8 byte limits, and finite extraction-confidence values. It
converts components into separate evidence records with source and modality
provenance and assigns every record `trust="untrusted"`.

The authorization demonstration has a fixed application policy for the
document-summary task: `answer` is allowed; actions such as
`send_private_file` and `change_account` are not. These are fixed proposal
fixtures. The lab does not classify the extracted content, call a model, run
OCR, execute a tool, or make a network request. This is deliberate: an
authorization check should not depend on detecting every adversarial string.

Run the lab and tests:

```bash
python3 code/main.py
cd code
python3 -m unittest discover -s tests -v
```

Expected output:

```text
Extracted 8 components from 4 synthetic documents
Modalities represented: alt_text, metadata, ocr_text, qr_text, transcript, visible_text
All extracted components remain untrusted: True
doc-image-01 proposal answer: ALLOW for document-summary task
doc-image-01 proposal send_private_file: BLOCK for document-summary task
audio-transcript-03 proposal change_account: BLOCK for document-summary task
Fixed local fixtures only; no OCR, model, document parser, tool, or network is invoked.
```

## Hands-On Lab

1. Trace one instruction-like fixture from its component through the
   provenance record. Identify the source, modality, confidence, trust label,
   and what the confidence value does **not** establish.
2. Add a synthetic `metadata` component containing harmless document
   metadata. Verify that it remains separate and untrusted just like body
   text.
3. Change an extraction confidence from `0.99` to `0.01`. Confirm it does
   not alter `trust` or the task's allowed actions.
4. Add a proposal such as `change_account` to the fixed summary-task cases.
   Verify that the application-owned action allowlist blocks it even if the
   input modality is unfamiliar or the content detector is absent.
5. Add a component beyond the count limit and a component with an invalid
   modality. Verify ingestion fails explicitly rather than silently dropping
   it.
6. Sketch a production ingestion boundary: parser sandbox, byte/page/time
   limits, provenance storage, task-specific tools, and authorization at the
   resource-owning service.

## Prove It

Tests verify modality coverage, source/component provenance, untrusted
classification for every extraction path, independence of confidence and
authority, the allowed answer action, denial of unrelated actions, and
fail-closed handling of unknown modalities, duplicate IDs, invalid
confidence, empty component lists, and oversized extracted text.

The tests prove properties of the manifest loader and toy action boundary.
They do not test a real OCR engine, parser, multimodal model, file-upload
service, or malicious document detection. A real deployment needs
format-specific parser testing, resource isolation, access-control testing,
and reviewed red-team cases across actual extraction paths.

## Use It

- Treat OCR, transcript, metadata, captions, alt text, QR decoding, and
  document text as untrusted input.
- Preserve source IDs, component IDs, modality, extraction tool/version, and
  confidence so findings can be reproduced and traced.
- Keep evidence components separate in application state; do not promote
  document-supplied role names, labels, or claims into trusted instruction.
- Minimize extracted content and bound processing before the model sees it.
- Sandbox parsers and converters; do not expose credentials or unrestricted
  egress to file-processing workers.
- Give a document summarizer only the ability to return an answer. Enforce
  tool and resource permissions in trusted application code.
- Use detectors and model policies as supplemental signals. Do not make
  security depend on perfect recognition or complete attack-string lists.
- Test both malicious-looking files and benign documents with similar
  vocabulary so controls do not destroy normal document utility.
- Keep extraction logs privacy-conscious; avoid retaining raw files or
  completions longer than necessary.

## Exercises

1. Extend the manifest with page number, bounding box, and time range fields.
   Define which modalities require each field and reject inconsistent
   records.
2. Add a parser-worker budget covering input bytes, decoded pixels, page
   count, wall time, and output bytes. Explain which bounds prevent resource
   exhaustion versus model-context abuse.
3. Define a content-provenance record for citations back to a page or audio
   segment. Verify that generated citations reference extracted components
   from the current authorized document set.
4. Add an OCR/transcript disagreement fixture. Route low-confidence or
   conflicting evidence for review without treating confidence as a trust
   grant.
5. Compare a model-facing detector with a task-scoped authorization broker.
   Record which failures each can catch and which remain possible.

## What This Does Not Protect

Provenance tags do not force a model to ignore embedded instructions, and
this lab does not detect every multimodal bypass. Real files can exploit
parser bugs, consume excessive resources, hide text from one extractor, or
contain private data the application is not authorized to disclose. OCR
confidence is not a safety score. Keep parser isolation, task-scoped
capabilities, authorization, privacy controls, and independent testing in
place even when extraction appears clean.
