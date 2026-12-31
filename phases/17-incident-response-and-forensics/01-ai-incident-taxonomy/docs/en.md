# AI Incident Taxonomy

## The Problem

In synthetic incident `INC-42`, an assistant might have admitted an
out-of-scope report into model context. One message claims it was sent to
the user, but the outbound records have not been checked. Treating every
alert as confirmed disclosure creates bad decisions; treating all blocks
as evidence of safety can hide related failures.

## The Concept

Track three separate dimensions: the boundary involved, the observed
effect, and confidence in the evidence. Classify the effect at the
receiving system, not the model proposal.

| Observation | Strongest conclusion in this fixture |
| --- | --- |
| Verified access denial | This attempt was prevented at that boundary |
| Verified context admission | Out-of-scope content reached model context |
| Unverified disclosure report | External impact remains suspected |
| Verified unauthorized tool commit | A protected operation produced an effect |

**Deep dive: distinguish incident state from response urgency.** A
suspected event may still justify immediate containment when potential
impact or current exposure is high. Scope by tenant, data sensitivity,
affected recipient, and persistence; revise confidence as new records
arrive. An internal exposure may itself be external to your organization
if the model provider is a third party. The lab's context/output distinction
uses a fictional internal model boundary. A denial in one trace is not
evidence that other traces were prevented.

## Build It

`Observation` records `boundary`, `outcome`, and `evidence_verified`.
Reject invalid boundary/outcome combinations. Unknown or unverified
outcomes remain suspected; verified effects route to the appropriate
response. Input sightings are already flagged as potentially unauthorized:
the classifier does not decide whether ordinary successful activity is
an incident.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
blocked: prevented -> monitor
context-admitted: internal-exposure -> contain-and-scope
disclosed: suspected -> investigate
committed: confirmed-impact -> escalate
```

The disclosure allegation stays suspected; context admission is separately
confirmed and warrants containment, even with outbound impact unresolved.

## Prove It

Tests cover prevention, internal exposure, unverified observations,
confirmed effects, and an impossible stage/outcome pairing.

## Use It

Maintain a revisable incident record with the category, confidence,
source reference, owner, and next question. Pair it with a separately
defined severity and escalation policy. Use the trusted producer decisions
from Phase 16, not untrusted conversation text, as the first evidence.

## Exercises

1. Add a separate scope for downstream data retention.
2. Write two classifications for the same signal before and after verification.
3. Define when suspected impact still requires immediate escalation.

## What This Does Not Protect

This is not a regulatory reporting taxonomy, a severity calculator, or
an evidence verifier. Classification does not establish motive, full
impact, or the completeness of collection.
