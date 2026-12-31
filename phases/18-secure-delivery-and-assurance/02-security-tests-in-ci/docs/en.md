# Security Tests in CI

## The Problem

The report assistant's pull request is green, but its utility test was
skipped. An older revision has a passing record for that test. A gate
that searches for any green result can promote a revision it never measured.

## The Concept

CI evaluates the exact revision or artifact that will ship. Keep the
required check inventory in a protected policy, and obtain results from a
trusted producer. A passed check, skipped job, cancelled run, failed test,
and missing result are different states; only `passed` qualifies here.

**Deep dive: build a verifiable evidence path.** CI check names by
themselves do not authenticate the workflow that produced them. Bind the
result to the workflow, runner trust boundary, candidate revision, and
fixture version. Protect test fixtures and gate logic from unreviewed
changes. Use deterministic offline tests in the fast path and separate
slower checks where needed, but require their exact outputs when they are
mandatory. Resolve retries using trusted attempt ordering rather than
choosing the most convenient result. The lab intentionally rejects
multiple records for the same requirement and revision.

## Build It

`gate` selects exact revision/check matches for the two configured
criteria. It reports missing, ambiguous, or non-passing evidence.
Unrelated checks and old results cannot satisfy a required check.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
current pass: eligible
stale result: utility:missing
skipped check: utility:not-passed
```

Only current, explicit passes for both required checks make the candidate
eligible.

## Prove It

Tests verify revision binding, missing checks, skipped or failed statuses,
ambiguous results, and a complete passing suite.

## Use It

Run the course's repository verifier in CI and publish scoped artifacts
with results, not raw prompts or secrets. Use Phase 16's labeled fixture
method for regression tests. Evaluate merge and deployment identities
explicitly if CI tests a different revision from a feature branch.

## Exercises

1. Add a mandatory audit-coverage check.
2. Design an authenticated retry record with a unique attempt number.
3. Demonstrate why a passing scan on the prior revision cannot clear a new one.

## What This Does Not Protect

No workflow is installed and no CI service is contacted. The gate assumes
trusted results and does not verify signatures, runner integrity, or
whether a test genuinely exercised the intended boundary.
