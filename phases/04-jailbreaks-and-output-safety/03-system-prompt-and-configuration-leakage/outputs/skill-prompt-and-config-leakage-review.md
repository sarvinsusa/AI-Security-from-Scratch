# Skill: Prompt and Configuration Leakage Review

Use this checklist when reviewing an LLM integration for system-prompt,
configuration, or credential exposure.

## Data inventory

- [ ] Classify each prompt field as public, internal, or secret.
- [ ] Identify any API keys, passwords, session tokens, customer records, or
  private endpoints in prompts, retrieved content, tool results, examples,
  and debug context.
- [ ] Document why each non-public value must be visible to the model.

## Architecture

- [ ] Keep credentials and authorization state in trusted server-side code.
- [ ] Build model context from an allowlist; do not serialize whole config
  objects or environment mappings.
- [ ] Fetch secrets only inside the service that performs the authorized
  operation.
- [ ] Enforce identity, resource permissions, approval, and budgets outside
  the model.
- [ ] Treat system-prompt wording as guidance, not confidentiality or access
  control.

## Detection and response

- [ ] Use unique synthetic canaries for controlled leakage tests; never use
  real credentials as markers.
- [ ] Test safe public answers to catch overbroad output blocking.
- [ ] Treat exact-canary scans as narrow signals, not proof of no leakage.
- [ ] Keep raw sensitive completions out of logs and reports.
- [ ] If a real credential may have been exposed, revoke/rotate it and follow
  incident response.
- [ ] Review provider traces, caches, observability, and retention separately.
