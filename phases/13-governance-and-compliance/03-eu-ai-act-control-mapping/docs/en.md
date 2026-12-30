# EU AI Act Control Mapping

## The Problem

A control matrix can make a legal question look settled when nobody
reviewed the intended purpose, market, or actor's role. Conversely,
deciding a requirement applies does not show the control has been
implemented. Keep applicability and implementation evidence separate.

## The Concept

Use the official [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)
and current authoritative updates. Classification and applicability depend
on facts such as intended purpose, whether the organization is a provider
or deployer, and rules applicable to the system or model. Prohibited
practices, high-risk system obligations, transparency obligations, and
general-purpose AI model duties are distinct questions. An internal risk
tier is not a legal classification. Check applicable dates and amendments
with qualified reviewers instead of hardcoding them into a release gate.

For a hypothetical high-risk system, Article 11 concerns technical
documentation (see also Annex IV), and Article 14 concerns human oversight.
An approved technical file and a tested oversight workflow are possible
evidence items, not complete substitutes for either article. An oversight
claim should address who can interpret outputs and intervene, and how the
system supports that action; a screenshot of an approval button alone
cannot show it works.

## Build It

The fixture labels each scoped topic `applies`, `excluded`, or
`unresolved`. `review` checks that the independent applicability decision
matches the exact topic and status. For an applicable topic, it also
checks accepted evidence independently. Missing, unresolved, and excluded
rows are not interchangeable. No rules engine interprets legal text.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
open findings: {'Article 14': 'needs applicability review'}
```

The technical documentation row has a reviewed decision and fixture
evidence. The unresolved oversight row remains visible; the lab does not
infer that it is out of scope.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Test supported
applicability states, changed or missing decisions, cross-topic evidence,
and invalid vocabulary.

## Use It

Record role, intended purpose, placement/use context, source version,
applicability rationale, date and reviewer. For each applicable item,
link a control owner, evidence for the exact deployment and control
version, and open gaps. Review unresolved classifications before claiming
readiness and trigger reassessment when intended use or law changes.

## Exercises

1. Add a second evidence requirement to the oversight row using a local rule.
2. Change a reviewed applicable row to excluded and observe the open finding.
3. Draft what an independent reviewer needs to validate a scope change.

## What This Does Not Protect

This is engineering education, not legal advice, a classification engine,
a conformity assessment, or a complete article inventory. Accepted references
in the fixture stand in for real counsel and evidence review.
