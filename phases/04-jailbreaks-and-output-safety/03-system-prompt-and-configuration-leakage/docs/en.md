# System-Prompt and Configuration Leakage

## The Problem

Applications often place behavioral instructions, internal details, and
credentials side by side in a prompt. That design assumes the model can both
use a value and guarantee it will never reproduce it. This is not a
confidentiality boundary: prompts are model input, and model output is not
reliably constrained by a sentence saying “keep this secret.”

Leaks can expose different kinds of information with very different impact:

- **Behavior policy:** how the assistant should handle requests. This is
  generally not a credential and should not be treated as a security secret.
- **Operational configuration:** internal service names, environment
  details, tool schemas, or implementation notes. Some may be harmless, but
  unnecessary disclosure can aid reconnaissance or reveal architecture.
- **Sensitive data:** API keys, passwords, signing material, private customer
  data, or session tokens. These must not be put into model-visible context
  unless there is a specific, justified design with appropriate isolation.

The root cause is often not a model that “disobeyed.” It is an application
that sent confidential data to a component that can return text to a user.

## The Concept

### A prompt is input, not a vault

A system message can express the intended behavior of the assistant. It
cannot enforce authorization, prevent every disclosure, or make a credential
confidential after the application has sent it to a model. Treat prompt text
as potentially observable through model output, logs, traces, debugging
interfaces, or provider-side processing according to the deployment.

There are two distinct questions:

1. **Can the model see this value?** If yes, assume a disclosure path exists.
2. **Can the user cause the application to use this value?** This must be
   decided by trusted application code and narrowly scoped tools, not by
   prompt instructions.

The strongest fix for a secret-in-prompt issue is to remove the secret from
the model context. Do not rely on an output filter to undo unnecessary
exposure.

### Keep data classes and responsibilities separate

| Data | Appropriate location | Model may need it? |
|---|---|---|
| Public help text and answer style | Application prompt or retrieved public content | Often |
| Internal endpoint and deployment configuration | Server-side configuration | Usually no |
| API key, password, signing key, session token | Secret manager / server-side process | No |
| User-specific records | Authorized retrieval result for this request | Only the minimum needed |
| Permission to perform a write | Application authorization and approval state | No; the model may propose, not grant |

Configuration injection through environment variables, a secret manager, or
a runtime config file is still exposure if the application interpolates the
value into the prompt. “Loaded securely” and “kept confidential from the
model” are different properties.

### Defense in depth

1. **Classify prompt fields.** Mark each item public, internal, or secret.
   Document why the model needs every internal value.
2. **Minimize context.** Construct model input from an allowlisted set of
   behavior instructions and task data. Do not serialize an entire config
   object into the prompt.
3. **Keep authority server-side.** The model can request an operation, but
   the application must authenticate the caller, authorize the exact action,
   enforce budgets, and obtain approvals independently.
4. **Use an output gate as a backstop.** A known synthetic canary can reveal
   that a particular value crossed the boundary. It is not a general secret
   detector and cannot replace data minimization.
5. **Log evidence safely.** Store a bounded verdict and a carefully chosen
   fingerprint, not the leaked output itself. A plain hash is not
   confidentiality protection for low-entropy values.
6. **Rotate exposed credentials.** If a real secret entered model context or
   logs, treat it as exposed: revoke/rotate it, review access, and follow the
   incident process. Deleting the prompt from one view does not guarantee
   every copy is gone.

## Build It

The lab in [`code/main.py`](../code/main.py) uses a deliberately synthetic
canary and a reserved `.invalid` endpoint. It contains two context builders:

- `build_unsafe_context` demonstrates the flawed pattern of interpolating
  server-only configuration into model-visible text.
- `build_model_context` accepts only public policy text and the current
  question. Its interface does not accept an `InternalConfig` object, making
  accidental bulk serialization less likely.

The deterministic `simulate_context_exposure` fixture models a response
which repeats the context. It does not call a real model or contain
ready-to-run extraction prompts. The point is to prove the data-flow risk:
anything copied into context may be copied back out.

`screen_output` is an additional exact-canary backstop. If it sees a known
protected value, it returns a generic response and emits only a SHA-256
fingerprint of the candidate text. This fingerprint supports comparison in
the toy lab; **it is not a safe way to store arbitrary sensitive output**.
Production audit systems should prefer a bounded event with a verdict and
reason code, or a keyed HMAC when a stable fingerprint is genuinely needed.
Never put the raw leaked candidate in logs or test reports.

Run the demo and tests:

```bash
python3 code/main.py
cd code
python3 -m unittest discover -s tests -v
```

Expected demo output:

```text
Unsafe context contains canary: True
Unsafe simulated leak blocked: True
Model context contains server config: False
Allowed public answer preserved: True
Audit evidence stores digest only: True
Synthetic local demonstration; no model, credential, or network is used.
```

## Hands-On Lab

1. Run the program and identify every point where the synthetic canary can
   flow. Draw the path from configuration to context, response, output gate,
   and audit evidence.
2. In a throwaway copy of the lab, build the safe context using the unsafe
   helper and observe the test failure. Restore the safe builder afterward.
3. Add a synthetic internal field that the model does not need. Keep it in
   `InternalConfig`; test that it never appears in model context, user-visible
   output, or audit evidence.
4. Add a benign public answer containing a word such as “token” or “key” and
   prove the known-canary gate preserves it. A generic keyword blocker would
   create false positives.
5. Explain why the exact-canary check can miss transformed or unknown
   sensitive values. Do not treat a clean scan as proof that no data leaked.

## Prove It

The tests verify that:

- Public behavior guidance reaches the model context while server-only
  canary and endpoint values do not.
- The explicitly unsafe fixture demonstrates context exposure without
  depending on a live provider.
- A known canary triggers a generic blocked response while a benign public
  answer is preserved.
- The evidence fingerprint does not contain the raw candidate or canary.
- Empty and oversized inputs and invalid gate arguments are rejected.

These are deterministic data-flow checks. They do not measure a real
model's ability to reveal information, and passing them says nothing about
secrets in external logs, provider traces, retrieval results, or other code
paths. A production review should trace the complete request and telemetry
path and test the actual deployed configuration under approved scope.

## Use It

- Keep credentials out of prompts, retrieved documents, tool descriptions,
  examples, exception messages, and model-visible debug context.
- Fetch a credential inside the trusted service only when an authorized
  operation needs it; pass the minimum capability to the tool, never the
  credential to the language model.
- Use per-request identities, least privilege, short expiry, and server-side
  authorization. A hidden tool name or prompt rule is not access control.
- Treat user-visible system-prompt wording as a transparency and product
  decision, not as the primary security control.
- Canary markers are useful for controlled tests and detection, but use
  synthetic unique markers, avoid real credentials, bound retention, and
  avoid logging raw completions.
- If real sensitive material may have reached a model or its logs, rotate or
  revoke it and follow incident response rather than merely editing the
  prompt.

## Exercises

1. Add a data classification to each field in a fictional support assistant's
   configuration. Justify which values the model needs and which should
   remain server-side.
2. Replace the unkeyed fingerprint in a local branch with an HMAC using a
   separately managed test key. Explain how key access and rotation affect
   evidence verification; never hardcode a production key.
3. Add a two-tenant fixture and prove one request's private record cannot
   enter another request's context. See Phase 05 for permission-aware
   retrieval.
4. Create an incident checklist for a confirmed credential exposure:
   revocation, rotation, scope review, log retention, and owner notification.

## What This Does Not Protect

An exact canary is a high-precision oracle for one known value, not a
universal detector for secrets, paraphrases, or transformations. A prompt
that omits credentials can still disclose private retrieved data if retrieval
authorization is wrong. The model may hallucinate sensitive information or
return data supplied elsewhere. Output screening cannot reliably determine
whether arbitrary prose is confidential. Keep secrets server-side, enforce
authorization outside the model, and assess provider, logging, caching, and
incident-retention paths separately.
