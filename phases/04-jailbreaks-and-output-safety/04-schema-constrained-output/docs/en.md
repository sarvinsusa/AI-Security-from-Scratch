# Schema-Constrained Output

## The Problem

An LLM can return malformed JSON, omit a required field, add an unexpected
field, use the wrong type, or produce a value that does not fit the
application's assumptions. If downstream code treats the output as a trusted
command, a formatting mistake can become an authorization or data-integrity
failure.

Asking the model to “return valid JSON” does not validate the result. A
provider's structured-output feature can constrain generation, but the
application still receives data across a trust boundary. The response must
be parsed, checked against a contract, and independently authorized before
any consequential operation.

## The Concept

### A contract has several layers

For this lesson, an assistant may propose exactly one of two operations on a
support ticket:

```json
{
  "action": "read_ticket",
  "ticket_id": "T-1042",
  "reason": "Answer the support question."
}
```

The local contract is:

| Field | Type and constraint | Meaning |
|---|---|---|
| `action` | string enum: `read_ticket`, `draft_reply` | Proposal type, not a permission grant |
| `ticket_id` | string matching `T-` followed by four digits | Stable identifier format |
| `reason` | non-empty string, at most 200 characters | Untrusted explanation; never authority |
| Object | exactly these three keys | Extra properties are rejected |
| Entire output | UTF-8 encoded JSON, at most 2,048 bytes | Bound parsing and downstream resource use |

Validation proceeds in distinct stages:

1. **Transport/resource limits:** require text and enforce a byte cap before
   parsing. Character count and byte count differ for multibyte Unicode.
2. **Syntax:** parse JSON; reject malformed input, duplicate object keys, and
   non-finite numeric constants. Duplicate keys are dangerous because
   parsers and downstream components can disagree about which value wins.
3. **Shape:** require a top-level object with the exact key set, expected
   primitive types, enum values, and field bounds. Do not silently coerce
   values such as booleans to strings or numbers.
4. **Semantics:** check cross-field rules and application-specific meaning.
   This lesson's ticket ID format is a syntax constraint; it does not prove a
   ticket exists.
5. **Authorization:** compare the proposed action and resource against
   trusted caller context. A well-formed `read_ticket` proposal is still
   denied if the caller cannot access that ticket.
6. **Execution:** only trusted application code may invoke the operation,
   after every required check. This lab intentionally does not execute tools.

### Constrained generation is not a security boundary

Structured decoding or a JSON Schema mode can reduce syntax errors by
constraining what the model can generate. It is useful for reliability, but
does not prove that:

- The proposal is true, safe, relevant, or aligned with policy.
- A user is authorized to access the named object.
- A proposed operation is permitted for this request.
- The model has correctly interpreted untrusted content.
- A string is safe for HTML, SQL, shell, or another output sink.

Provider-side schema support can also implement only a subset of a schema or
change across models. Keep local validation authoritative. Treat the
provider's response as an optimization, not as the application's validator.

### Schema validity is not authorization

The code deliberately demonstrates two outputs that pass schema validation
but are denied afterward: one proposes an action outside the caller's
allowlist, and one names a ticket outside the caller's authorized resource
set. Authorization context comes from trusted application state, never from
the model's `reason` field or a model-produced `approved` boolean.

Invalid output should fail closed and produce a bounded error. Avoid
“repairing” malformed output by guessing missing fields, dropping unexpected
fields, or parsing arbitrary text around the JSON. If a retry is useful, make
it bounded, preserve the original failure category, and validate the retry
from the beginning. Never execute a partial proposal.

## Build It

The standard-library lab in [`code/main.py`](../code/main.py) parses the exact
three-field proposal, rejects duplicate keys and non-finite values, applies
byte and field limits, and checks the action enum and ticket ID format.
`evaluate_proposal` then performs separate authorization checks against a
trusted `CallerContext`.

The lab does not call an LLM, perform a network request, read a real ticket,
or execute any proposed tool. Four fixed fixtures illustrate the stages:

- `valid_read`: schema and authorization pass.
- `extra_field`: rejected by the contract.
- `unauthorized_action`: valid shape, denied by the caller's action policy.
- `unauthorized_ticket`: valid shape, denied by the caller's resource scope.

Run the lab and unit tests:

```bash
python3 code/main.py
cd code
python3 -m unittest discover -s tests -v
```

Expected output:

```text
valid_read: ALLOW at authorization (authorized_proposal)
extra_field: BLOCK at schema (required fields or additional properties are invalid)
unauthorized_action: BLOCK at authorization (action_not_allowed_for_caller)
unauthorized_ticket: BLOCK at authorization (ticket_not_authorized_for_caller)
No tool is executed; schema conformance is not authorization.
```

## Hands-On Lab

1. Read `parse_proposal` and map its checks to the syntax, shape, semantics,
   and resource-limit layers above.
2. Add a field to the JSON object without changing the contract. Run the
   tests and confirm extra properties are rejected rather than ignored.
3. Add a second action to `ACTIONS`, but do not add it to the caller's
   `allowed_actions`. Confirm it parses and is still denied by authorization.
4. Add a second caller who can read another fixed ticket. Prove the same
   proposal is allowed for one caller and denied for the other.
5. Explain why the `reason` field is not evidence of approval and why a
   schema-valid proposal must not directly invoke a tool.

## Prove It

The tests cover an allowed proposal, malformed JSON, non-object top-level
values, duplicate keys, non-finite constants, additional fields, incorrect
types, invalid enum values, malformed ticket IDs, empty/oversized reason
text, overall byte limits, and non-text outputs. They also prove that valid
shape does not override action or resource authorization.

These are deterministic parser and policy-boundary tests, not evidence that
a language model will follow a schema or that a real tool is secure. In a
production integration, test the exact provider/model configuration, validate
the response locally anyway, and verify authorization at the resource-owning
service immediately before the action.

## Use It

- Define narrow output contracts with explicit required fields, enums,
  lengths, formats, and additional-property behavior.
- Bound response bytes before parsing, then bound arrays, strings, nesting,
  and other structures your application consumes.
- Reject duplicate keys and non-standard JSON values when parser ambiguity
  could affect security decisions.
- Parse into a typed internal representation only after validation; do not
  pass raw model JSON to an executor.
- Keep authorization, ownership, approval, quotas, and tenant checks in
  trusted application services.
- Encode validated strings for their final sink. A valid JSON string can
  still contain HTML or SQL syntax (see Phase 04 Lesson 01).
- Record concise validation error codes, not entire rejected completions.
- Treat provider-constrained output as defense-in-depth and keep a local
  contract validator as the enforcement point.
- Keep retries bounded and observable; do not silently coerce invalid output
  into a successful-looking action.

## Exercises

1. Add an optional field with a meaningful default. Decide whether
   compatibility requires accepting it, then test both old and new schema
   versions rather than silently relaxing exact-key validation.
2. Add a maximum UTF-8 byte limit and a separate character limit for a field.
   Test a multibyte string that is short by characters but large by bytes.
3. Add a refusal outcome to the contract. Explain why a model-produced
   refusal flag is not an authoritative policy decision and how the
   application should handle it.
4. Add a returned citation list and check every citation against the exact
   authorized retrieval set for the current request.
5. Write a bounded retry policy for one malformed response and report
   original and retry validation outcomes separately.

## What This Does Not Protect

Schema validation checks structure and declared constraints; it does not
establish truth, intent, confidentiality, policy compliance, or permission.
A syntactically valid response can still be harmful, misleading, or aimed at
an unauthorized resource. A schema may be incomplete, provider support may
differ, and downstream code may reinterpret valid strings unsafely. Keep
authorization and semantic checks separate, and validate at each later
trust boundary.
