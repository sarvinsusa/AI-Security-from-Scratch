# Skill: Schema-Constrained Output Review

Use this checklist before allowing model-produced structured data to affect
application behavior.

## Contract

- [ ] Define exact required fields, types, enums, formats, and size limits.
- [ ] Decide explicitly whether additional properties are rejected.
- [ ] Bound total response bytes before parsing and bound nested collections.
- [ ] Reject malformed JSON, duplicate keys, and non-standard numeric values
  where parser ambiguity matters.
- [ ] Avoid implicit type coercion, guessed defaults, and silent repair.

## Trust and authorization

- [ ] Parse into a typed internal representation only after validation.
- [ ] Treat every field, including `reason`, as model-authored untrusted data.
- [ ] Authorize action and resource against trusted caller/request context.
- [ ] Recheck permissions at the resource-owning service before execution.
- [ ] Keep provider constrained decoding as defense-in-depth, not the
  enforcement point.
- [ ] Encode accepted strings for their final output sink.

## Failure handling

- [ ] Fail closed on invalid shape or authorization, with bounded error codes.
- [ ] Keep raw rejected completions out of logs unless retention is justified
  and protected.
- [ ] Bound retries, validate retries from scratch, and preserve failure
  telemetry.
- [ ] Test valid allowed behavior as well as malformed and denied cases.
