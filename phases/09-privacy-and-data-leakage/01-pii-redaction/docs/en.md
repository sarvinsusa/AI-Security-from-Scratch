# PII Redaction

## The Problem
Users paste emails, card numbers and SSNs into chatbots. That text goes to a model provider, lands in logs and traces, and may end up in fine-tuning data. Once it leaves your boundary you can't pull it back.

## The Concept

Redaction has three steps: detect a candidate, validate that it is the intended
data type, and replace it with a stable scoped placeholder. Restoration stays
inside the trusted application; the model and telemetry never receive the
vault.

The lab is **pseudonymization**, not anonymization. The original value is
recoverable from the vault, and stable tokens reveal repetition within the
conversation. Treat the vault as sensitive as the original prompt. Candidate
validation (such as a Luhn checksum) checks structure, not whether a value
was actually issued or belongs to the requester.

## Build It
`code/main.py` builds a `Redactor` that:
- detects EMAIL, CARD, SSN, PHONE and IP with regexes
- **validates** matches to cut false positives: the **Luhn checksum** for cards and SSA rules for SSNs, so an order number isn't redacted as a card
- replaces each value with a **stable placeholder** (`[EMAIL_1]`), so the same value always maps to the same token and the LLM can still reason about the text
- keeps a per-conversation **vault** so the app can `restore` placeholders in the model's reply

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

```text
to LLM : Hi, I'm Jane. Email [EMAIL_1] or call [PHONE_1]. Card [CARD_1], SSN [SSN_1]. Order #1234567890123456. Also cc [EMAIL_1].
restored: I emailed jane.doe@example.com about card 4111 1111 1111 1111.
```

The duplicate email becomes the same token; the synthetic order number and
name remain. The second line is a local restoration demo, not a safe log.

## Prove It
```bash
cd code && python3 -m unittest discover -s tests
```
The tests show that every PII type is removed, that placeholders are stable and the round-trip is exact, and that invalid cards and SSNs are left alone. They also cover a **known gap**: names are not detected.

## Use It
Microsoft Presidio, AWS Comprehend PII, Google Cloud DLP and LLM gateways do the same job. They add NER models for names and addresses and support many locales. Redact before logging and tracing too, not just before the model call.
Suppress or quarantine text when redaction is required but fails. Do not
blindly restore tokens emitted by an untrusted model: it can invent or
replay a token. Authorize the destination and exact field, restrict
restoration to the intended user-facing path, and expire the vault.

## Exercises

1. Add a second locale and its test fixtures.
2. Prove one user's vault cannot restore another user's placeholder.
3. Add a canary scan to the repository's logs and test artifacts.

## What This Does Not Protect
Regexes miss names, addresses, free-text health details and PII in other languages or formats. Quasi-identifiers (ZIP + birthdate + gender) can re-identify people even when nothing on its own looks like PII. Keep the vault scoped to one conversation and user. A shared vault would let one user restore another user's placeholders.
