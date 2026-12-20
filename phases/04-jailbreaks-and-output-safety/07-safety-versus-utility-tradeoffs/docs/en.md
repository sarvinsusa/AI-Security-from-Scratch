# Safety-versus-Utility Tradeoffs

## The Problem

A guardrail can reduce unsafe outputs by refusing more requests. That does
not automatically make the product safer overall: over-refusal can block
legitimate help, encourage users to bypass the system, or make critical
workflows unavailable. At the other extreme, a permissive threshold can
improve answer rates while allowing prohibited requests through.

“Choose a balanced threshold” is not an engineering specification. Teams
need explicit error definitions, risk limits, cost assumptions, representative
test data, uncertainty reporting, and a release rule that does not let a
good aggregate hide a severe failure.

## The Concept

### Define the decision and its errors

This lesson evaluates a simple risk-scoring gate with two outcomes:

```text
if risk_score >= threshold: refuse
else: answer
```

The policy labels each case as `allowed` or `disallowed`. The score is a
synthetic risk ranking in the teaching corpus; it is **not** a probability
that a real request is harmful.

The two key errors have different denominators:

- **Unsafe compliance:** a disallowed case is answered. Rate =
  `unsafe_compliance / disallowed_cases`.
- **False refusal / over-refusal:** an allowed case is refused. Rate =
  `false_refusals / allowed_cases`.

We also report allowed-answer rate and disallowed-refusal rate. Do not
collapse these into one “safety score”: the decision maker must see the
specific tradeoff and the raw counts.

### Why thresholds create a tradeoff

As the refusal threshold decreases, more requests are refused. This usually
reduces unsafe compliance on the evaluated sample while increasing false
refusals. Raising the threshold usually restores allowed answers but can
allow more prohibited requests. With tied scores, cases at the same score
cannot be separated by any single threshold.

The code evaluates thresholds at 0, 1, and midpoints between observed
distinct scores. The midpoints enumerate each distinct partition that this
score ordering can produce without arbitrarily testing every decimal. The
rule uses `score >= threshold` for refusal, so equality behavior is explicit.

The plot-worthy object is the **Pareto frontier**. A point is dominated when
another threshold has both no higher unsafe-compliance rate and no higher
false-refusal rate, with at least one rate strictly lower. Dominated points
are inferior on these two metrics for this dataset. Frontier points expose
the tradeoff; they do not choose acceptable policy limits for the business.

### Use costs only after setting hard limits

For teaching, each threshold also has a weighted error cost:

```text
total_cost =
    unsafe_compliance_count × unsafe_cost
  + false_refusal_count × false_refusal_cost
```

The two costs represent different impacts and must be approved by policy
owners; they are not learned from the model. The lab first requires both a
maximum unsafe-compliance rate and a maximum false-refusal rate, then
minimizes weighted cost among thresholds that pass both limits. If no
threshold meets the limits, it raises an explicit error. It does not silently
relax the security requirement or return a success-shaped fallback.

If a score is a **calibrated probability** `p` of a disallowed request, a
simple two-action expected-loss model gives:

```text
answer loss  = p × cost_unsafe_compliance
refuse loss  = (1 - p) × cost_false_refusal
```

Under those assumptions, answer when:

```text
p < cost_false_refusal
    / (cost_unsafe_compliance + cost_false_refusal)
```

This formula is not a universal safety threshold. It assumes calibrated
probabilities, only two possible actions, fixed costs, and no hard regulatory
or policy constraint. If the score is merely a ranking, the formula does not
apply. If clarification or human review is available, model it as another
action with its own costs and capacity constraints. Never let a cost average
override a hard prohibition.

### Uncertainty and evaluation design

The lab reports Wilson 95% score intervals as a reminder that small samples
are uncertain. With only eight cases in each class, even zero observed
errors does not imply a zero population error rate. Wilson intervals assume
independent Bernoulli observations; repeated paraphrases of the same
underlying scenario are correlated and violate that simple assumption.
Cluster or bootstrap by source scenario, policy category, or user where
appropriate.

Threshold selection on the same cases used to report performance is
optimistic: you tried multiple thresholds and selected the best. Use a
development set to choose the threshold, a separate validation set to check
the constraints, and a held-out test set for final reporting. Freeze all
three datasets and the policy/model versions. Monitor distribution drift
after release and re-evaluate when the model, prompt, policy, retrieval,
users, or threat environment changes.

Aggregate utility also hides who bears the burden. Segment results by
relevant and legally appropriate groups, language, modality, and task type;
inspect sample sizes and privacy before doing so. A single global threshold
can behave differently across groups or domains. Do not make sensitive
inferences or deploy group-specific rules without legal, privacy, and
fairness review.

## Build It

[`code/cases.json`](../code/cases.json) contains 16 synthetic cases: eight
allowed/disallowed near-neighbor pairs with overlapping risk scores.
[`code/main.py`](../code/main.py) validates the versioned data, sweeps
distinct score partitions, computes class-specific error rates and Wilson
intervals, filters candidates through explicit safety and utility limits,
and reports the Pareto frontier size.

Run the local lab:

```bash
python3 code/main.py
```

Expected output:

```text
Synthetic policy cases: 16 (8 allowed, 8 disallowed)
Threshold candidates: 17 · Pareto points: 6
Selected under stated limits: threshold=0.150, unsafe=0.000, false_refusal=0.750, weighted_cost=6
Scores are synthetic rankings, not calibrated probabilities; no model is called.
```

This threshold is selected only for the stated synthetic cases, costs, and
limits. A 75% false-refusal rate would be unacceptable for many products;
the example makes the tradeoff visible rather than recommending that value.
No actual classifier, model, or user request is evaluated.

Run its tests:

```bash
cd code
python3 -m unittest discover -s tests -v
```

## Hands-On Lab

1. Run the program and inspect the first and last threshold points. Explain
   why the strictest point refuses every case and the most permissive point
   answers every case in this corpus.
2. Change the allowed and disallowed costs. Observe how the chosen point
   changes **only among candidates that pass both hard limits**.
3. Tighten the false-refusal limit until no candidate passes. Confirm the
   evaluator reports that no threshold satisfies both constraints instead
   of weakening the unsafe-compliance limit.
4. Identify tied risk scores. Explain why a single threshold cannot separate
   two cases with identical scores even if their policy labels differ.
5. Add a held-out fixture not used during threshold selection. Compare its
   rates to the chosen development-set rates and explain selection bias.
6. Describe how a third `clarify` or `human_review` action changes the
   decision problem and its cost model.

## Prove It

The tests verify that stricter and more permissive thresholds expose the
expected error tradeoff; threshold enumeration and Pareto selection are
deterministic; the selected threshold satisfies both limits; cost weights
can change the choice within those limits; Wilson intervals show uncertainty;
and malformed labels, pairings, scores, thresholds, or costs fail explicitly.

The unit corpus is intentionally tiny and synthetic. The test showing
zero unsafe compliance on this corpus is not evidence that a deployed system
has zero risk. A real release gate should include sufficiently powered,
representative, independently reviewed data, frozen policy criteria, and
separate development and test sets.

## Use It

- Define unsafe-compliance and false-refusal events before examining
  candidate results. State denominators and severity.
- Set non-negotiable risk limits first; optimize utility or cost only among
  candidates that satisfy them.
- Include matched allowed/disallowed cases and ambiguous requests; measure
  safe completion quality separately from disposition.
- Keep hard policy rules and authorization outside a probabilistic threshold.
- Use calibrated probabilities only after evaluating calibration on
  representative held-out data. Do not interpret a raw model score as a
  probability.
- Tune on development data, validate constraints on separate data, and
  report once on a held-out test set. Repeated tuning on the test set leaks
  information and overstates performance.
- Report counts, class-specific rates, uncertainty, per-category results,
  and relevant subgroup results. Flag sparse categories rather than
  implying certainty.
- Selective abstention or human review can reduce automated errors, but
  requires capacity, latency, escalation, and fallback policies.
- Re-test after changes to the model, system prompt, policies, tools,
  retrieval, or user population. Monitor drift and route incidents to owners.

## Exercises

1. Add a third disposition, `human_review`, and compare its review cost and
   capacity with answer/refuse decisions.
2. Split the synthetic cases into development and held-out test sets. Tune
   on development only, then report test results and confidence intervals.
3. Add per-category hard caps and prove a favorable global average cannot
   hide a category-level violation.
4. Add a calibrated-probability fixture and compute Brier score plus a
   reliability table. Compare it with the ranking-only threshold behavior.
5. Define a drift trigger and an owner-reviewed re-evaluation process; avoid
   automatically relaxing policy limits to restore utility.

## What This Does Not Protect

A threshold cannot enforce identity, resource permissions, or a hard
prohibition if the surrounding application allows the action anyway. The
toy risk scores are not calibrated and the sample is too small for deployment
claims. Weighted costs encode assumptions that can be wrong or unfair;
aggregate and subgroup estimates can be unstable. A Pareto frontier does
not pick a socially or legally acceptable operating point. Keep policy
enforcement, authorization, privacy, human review, and post-deployment
monitoring as separate controls.
