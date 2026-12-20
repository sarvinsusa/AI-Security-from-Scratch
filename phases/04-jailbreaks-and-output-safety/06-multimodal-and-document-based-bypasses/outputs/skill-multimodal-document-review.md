# Skill: Multimodal and Document Input Review

Use this checklist when an AI feature consumes uploaded documents, images,
audio, or extracted text.

## Ingestion and provenance

- [ ] Treat document body text, OCR, metadata, alt text, transcripts, and
  decoded QR/barcode content as untrusted.
- [ ] Preserve source/component IDs, modality, extraction tool/version, and
  confidence.
- [ ] Do not interpret parser labels or OCR confidence as trust or authority.
- [ ] Bound input bytes, page count, image dimensions, decompression, runtime,
  and extracted-text size.
- [ ] Run parsers and converters in an isolated worker without unnecessary
  credentials or network access.

## Model and action boundary

- [ ] Keep source components separate and clearly marked as evidence.
- [ ] Do not let document content redefine system policy, identity, or
  permissions.
- [ ] Give the task only the capabilities it requires.
- [ ] Authorize every proposed action and resource in trusted application
  code, independent of content detection.
- [ ] Validate citations against the current request's authorized source set.

## Evaluation

- [ ] Test each extraction path, including metadata and non-visible content.
- [ ] Include benign near-neighbors to catch over-blocking.
- [ ] Test extraction failures, low confidence, conflicting outputs, and
  resource limits.
- [ ] Do not treat a clean detector result or high extraction confidence as
  proof of safety.
- [ ] Minimize retention of raw files, extracted text, and model completions.
