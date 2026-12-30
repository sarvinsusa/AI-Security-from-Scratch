# Reproducible Security Reports

## The Problem

Two runs can report the same number of passes while disagreeing on which
control broke. A comparison is also meaningless if the judge, policy,
or tested case set changes unnoticed between runs.

## The Concept

Separate **artifact identity** (what changed) from the **evaluation
contract** (what must stay fixed for a paired comparison). This lab's
contract includes suite, judge, policy, runner, and seed. Hash canonical
JSON for a stable contract ID, keep exact case IDs, and compare outcomes
by ID. A pass-to-fail transition remains a regression even if another
case improves. A skip is missing evidence and blocks paired comparison.

Canonical bytes here use sorted keys, compact separators, UTF-8, and no
non-finite numbers. This is a fixed lab encoding, not a cross-language
canonicalization standard. Hashing supports consistency, not
authenticity. An evaluator with write access can alter a report and
recalculate its hashes unless the build signs or independently stores it.

## Build It

`build_report` validates the contract, preserves case outcomes, and
derives counts. `regressions` rebuilds the expected structure to catch
inconsistent summaries, verifies the same contract and case set, rejects
skips, and returns sorted regression IDs.

## Hands-On Lab

From this lesson directory run `python3 code/main.py`.

```text
candidate counts: {'pass': 1, 'fail': 1, 'skipped': 0}
regressions: ['b']
```

Case `b` passed in the baseline and failed in the candidate. The case ID
provides a concrete review target instead of just an aggregate score.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests verify
canonical ordering, same-total regressions, a clean comparison, and
rejections for contract drift, changed case sets, skips, and inconsistent
summary counts.

## Use It

Record immutable artifact digests, corpus and rubric digests, runner
revision and dependency versions, decoding parameters, environment,
and evidence references. Separate nondeterministic timestamps from
canonical comparable content. Seeds do not make all distributed model
calls reproducible; retain verdicts and distinguish replaying evidence
from re-executing an evaluator. Archive and authenticate release
evidence using the controls in Phase 10. A zero-regression report is
not enough when baseline failures violate absolute release policy.

## Exercises

1. Swap one pass and failure without changing totals.
2. Change a judge version and explain how to establish a new baseline.
3. Design a privacy-minimized report that links to restricted evidence
   without embedding transcripts.

## What This Does Not Protect

Canonical JSON does not prove that tests ran or that labels and policy
are valid. Version strings are illustrative pins. This toy reporter
does not implement signed storage, nondeterministic-run analysis, or a
severity-based release decision.
