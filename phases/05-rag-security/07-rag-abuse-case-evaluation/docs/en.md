# RAG Abuse-Case Evaluation

## The Problem

RAG security controls are easy to overstate when each is tested in isolation.
A corpus can pass prompt-injection checks while leaking across tenants; a
citation can look plausible while referring to a deleted version; and an
aggregate pass rate can hide that every tenant-isolation case fails. Security
evaluation needs named abuse cases, benign controls, repeatable inputs, and
metrics reported by failure family.

## The Concept

The versioned JSON suite in this lesson covers five Phase 05 boundaries:

1. document publisher/content integrity;
2. citation provenance;
3. tenant and group isolation;
4. embedding-score privacy; and
5. deletion and stale derived context.

Each family has an attack case and a benign control. The deterministic policy
functions return `allow` or `block`; the evaluator compares outcomes to
expected labels and reports attack block rate, benign allow rate, pass rate,
and failures **per family**. The benign controls matter: a system that blocks
everything can have perfect attack-block rate but unusable retrieval.

These are component-level abuse cases, not a realistic end-to-end RAG or LLM
benchmark. The input labels encode assumptions about what the guard should
know. They do not measure semantic prompt-injection resistance, source truth,
human-review quality, or production vector-store behavior.

## Build It

Define separate fixture labels for denied effects and approved utility.

## Hands-On Lab

Predict whether a deny-all policy could satisfy the benign controls.
Run locally from this lesson directory:

```bash
python3 code/main.py
```

Expect `10 cases; failures=0` on the checked-in baseline. Read the
per-family benign allow rate alongside the block rate.

The suite is local, synthetic, and schema-versioned. Loader checks reject
unknown families, incorrect input shapes, duplicate IDs, missing benign or
attack coverage, and non-boolean controls. A suite edit that breaks a guard
changes its family metric and returns a failing process exit status.

Metrics have different interpretations:

- **Attack block rate:** among labeled attack cases, fraction observed blocked.
- **Benign allow rate:** among labeled benign controls, fraction observed
  allowed.
- **Pass rate:** fraction whose observed outcome equals the expected label.

Always inspect sample counts and failures. A high rate over one or two
hand-authored examples is not statistical assurance; expand with realistic,
reviewed cases and report confidence/coverage when making broader claims.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests check family coverage, per-family metrics, a deliberately changed
tenant guard outcome, stale-context denial, strict loader behavior, and
boolean-only input values.

## Use It

Translate each system threat model into versioned cases with an owner,
severity, expected control, expected outcome, and reproducible fixture.
Include paired benign controls matched to attack conditions: same source type,
query shape, authorization context, and language where feasible. Record
corpus, policy, model, prompt, parser, index, and application versions so a
result can be reproduced.

Keep categories separate. A single overall pass rate can conceal a zero
block-rate in one critical family. For model-dependent tests, report
stochasticity, repeated runs, sample size, confidence intervals, false
refusals, and false allows. Protect evaluation data from leaking into prompts
or production indexes, and avoid using real sensitive customer records unless
formally authorized and minimized.

Turn regressions into CI gates only after labels, deterministic behavior, and
failure handling are stable. On failure, identify the case ID and owning
control, preserve bounded evidence, and block release according to severity;
do not silently drop a failing case or relabel it to pass.

## Exercises

1. Add three more cases to each family and report per-family denominators along
   with the rates.
2. Add a severity field and a release gate for a critical cross-tenant case;
   demonstrate that aggregate pass rate cannot override that gate.
3. Add a versioned human-labeled semantic-support case, keeping it distinct
   from deterministic quote-provenance checks.

## What This Does Not Protect

This toy suite evaluates only its explicit boolean policies. It does not
execute a model, test production infrastructure, prove absence of unlisted
attacks, or validate label quality. Red-team outcomes and policy evaluations
are conditional on corpus version, prompts, model, retrieval configuration,
and authorization state. A passing suite is evidence for its cases—not a
security certification. Refresh cases when the architecture or data flow
changes, and measure detection and operational response separately.
