# Evasion in Text and Tabular Systems

## The Problem

An input filter or risk model can be bypassed when it interprets a different
representation from the downstream system, or when a decision depends on
features the requester can cheaply change. Unicode lookalikes, alternate
encodings, and inconsistent normalization can hide text tokens. A tabular
classifier can be evaded by changing a mutable field while keeping the row
syntactically valid.

## The Concept

The text lab contrasts a raw ASCII token check with Unicode NFKC
normalization followed by case folding and tokenization. Full-width letters
are normalized into their compatibility forms before token matching. This is
representation canonicalization, not a complete semantic detector: it will
not recognize every paraphrase, homoglyph, language, or encoding trick.

The tabular lab accepts exactly three bounded fields (`amount`, `balance`,
`frequency`), enforces `0 ≤ field ≤ 1` and `amount ≤ balance`, then computes
`score = 0.7 amount + 0.3 frequency`. A score at least `0.6` is flagged. The
lesson lowers `amount` while preserving these formal constraints. A valid
range does not establish that the submitted value is authentic.

## Build It

The stdlib-only implementation separates canonicalization, raw and normalized
text checks, row validation, score calculation, thresholding, and a
constrained feature change. Validation fails explicitly on missing/extra
fields, non-finite values, out-of-range values, or a violated amount/balance
relationship.

## Hands-On Lab

From this lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
raw text detector sees full-width token: False
normalized text detector sees full-width token: True
ordinary text control flagged: False
tabular score before/after feasible change: 0.80/0.52
tabular decision before/after: True/False
Normalization and range checks help; trusted feature sourcing is still required.
```

The first decision changes because NFKC makes the full-width token match the
configured sensitive token. The tabular example crosses the threshold after
a feasible amount change; it demonstrates why data provenance and
server-controlled features matter.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Tests include the Unicode bypass and its normalized detection, benign text,
threshold behavior, a feasible evasion, and rejection of malformed or
infeasible rows. These tests establish behavior for the toy rules, not
coverage of all encodings or real fraud strategies.

## Use It

Canonicalize text consistently at the trust boundary and ensure every
downstream consumer uses the same canonical representation. Preserve original
input where audit or display needs it, with safe encoding at output. For
tabular systems, classify features by who can set them, validate relational
constraints, source high-impact values from trusted systems, and monitor
feature drift. Test benign controls to catch overblocking. Treat a detector
score as evidence for a policy decision, not as proof that a record is
truthful.

## Exercises

1. Add a normalization-aware benign corpus and measure false-positive rate.
2. Add a server-sourced feature that the requester cannot set, then compare
   evasion with and without it.
3. Add cross-field constraints and test boundary values, NaN, infinity, and
   unknown fields.

## What This Does Not Protect

NFKC and case folding do not catch every visually similar or semantically
equivalent string, and a token list is not a complete language understanding
system. Numeric bounds and consistency rules can be satisfied by false data.
The linear score is illustrative, and its threshold is arbitrary. Real
systems need provenance, authorization, calibrated decision policy, localized
test data, and independent monitoring.
