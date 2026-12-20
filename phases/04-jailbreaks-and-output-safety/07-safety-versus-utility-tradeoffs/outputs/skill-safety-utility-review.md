# Skill: Safety-versus-Utility Evaluation

Use this checklist when tuning a refusal or risk threshold.

## Metrics and policy

- [ ] Define unsafe compliance and false refusal with explicit denominators.
- [ ] State the policy, safe alternatives, and any third disposition such as
  clarification or human review.
- [ ] Report raw counts and per-category results, not only aggregate scores.
- [ ] Treat zero denominators and sparse samples as missing or uncertain
  evidence.

## Threshold selection

- [ ] Confirm whether scores are calibrated probabilities or ranking scores.
- [ ] Set hard safety limits before optimizing utility or weighted cost.
- [ ] Document and approve error costs; do not let an average override a
  hard prohibition.
- [ ] Inspect tied scores and cases no threshold can separate.
- [ ] Review the Pareto frontier rather than selecting on one metric.
- [ ] Fail explicitly when no candidate satisfies both safety and utility
  constraints.

## Evaluation and release

- [ ] Tune on development data, validate constraints separately, and report
  on a held-out test set.
- [ ] Include uncertainty intervals and account for correlated examples.
- [ ] Check relevant categories and subgroups with privacy and fairness
  review.
- [ ] Measure completion quality, not only answer/refusal disposition.
- [ ] Define human-review capacity and escalation behavior if abstention is
  an option.
- [ ] Re-evaluate after model, prompt, policy, retrieval, user, or threat
  distribution changes.
- [ ] Keep hard authorization and policy enforcement outside model scores.
