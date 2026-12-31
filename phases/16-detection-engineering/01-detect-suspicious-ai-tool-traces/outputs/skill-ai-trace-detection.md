# Skill: AI Tool Trace Detection

- [ ] Audit the trusted policy outcome, not only model proposals.
- [ ] Strictly validate event schemas and reject unrecognized fields.
- [ ] Keep alerts explainable with named rules and source events.
- [ ] Correlate bursts by tenant and principal, and deduplicate deliveries before scoring.
- [ ] Test each rule with denied/allowed cases and time-window boundaries.
- [ ] Omit prompts and arguments; do not treat stable hashes as anonymous identifiers.
- [ ] Treat detection as evidence for response, not as authorization.
