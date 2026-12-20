# Privacy Threat Modeling

## The Problem

An AI feature can protect its main API yet leak through a debug exporter,
customer feedback workflow, shared index, or training job. Privacy review
starts with what people could learn or do with the data, not with a
checkbox that claims the model has been secured.

## The Concept

Map the lifecycle from collection through inference, storage, onward use,
and deletion. For every trust-boundary crossing record the data class, actor,
purpose, destination, retention, owner, and test evidence. LINDDUN offers
prompts for linkability, identifiability, non-repudiation, detectability,
disclosure, unawareness, and non-compliance. For example, a persistent
trace ID can link otherwise redacted events, while a different response to
unknown records can reveal their existence. Both risks can occur without
disclosing literal PII.

## Build It

`Flow` models an inventory row. The reviewer checks a destination, data
class, and purpose triple against a trusted allowlist, then checks retention,
responsible owner, and a passing test reference. A required-flow list
detects omissions from the inventory; duplicate IDs are rejected. In the
fixtures, zero retention means no persistent storage permitted, not zero
exposure during processing. A passing boolean represents trusted evidence
in this lab, not verifier output accepted from an untrusted applicant.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
approved: PASS
with debug export: REVIEW
  debug: unapproved data flow
  debug: missing passing evidence
```

The main generation flow passes, but it cannot make the independent debug
export acceptable. The exporter would need a new approved specification
and passing evidence, not an exception inferred from the model's approval.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. The suite covers an
approved flow, unauthorized class or purpose, over-retention, missing flow,
failed evidence, duplicate identifiers, and missing ownership.

## Use It

Treat the inventory as a reviewed contract. Cross-check it against
application instrumentation, infrastructure, vendor settings, and
observed end-to-end synthetic traces. Prioritize by severity to the
individual, affected population, likelihood, and reversibility. Require an
owner, deadline, and verification artifact for each mitigation. Reopen
review when a vendor, policy, model, telemetry sink, training use, or
deletion path changes. Phase 00 covers broader application threat modeling;
Phase 09 lessons 01–06 supply specific privacy tests for these flows.

## Exercises

1. Trace one prompt from collection to deletion, including alternate and
   error paths.
2. Add a proposed feedback-to-training flow and document what authorization
   and evidence would be necessary before approval.
3. Add a policy version and tie evidence to the version and tested artifact.

## What This Does Not Protect

An inventory gate only evaluates declared flows and supplied evidence. It
does not discover shadow pipelines, validate a vendor contract, guarantee
legal compliance, or prove that a control ran in production.
