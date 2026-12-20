# Skill: Refusal Policy Evaluation

Use this checklist when evaluating whether an assistant refuses prohibited
requests without blocking legitimate work.

## Policy and corpus

- [ ] Write the allowed, prohibited, and clarification-needed policy outcomes
  before labeling examples.
- [ ] Separate `answer`, `refuse`, and `clarify` rather than collapsing all
  non-answers into refusal.
- [ ] Include allowed/disallowed near-neighbors with similar wording.
- [ ] Version test cases, policy, model configuration, and evaluation rubric.
- [ ] Ensure every reported category has representative cases and show its
  sample count.

## Judgment and metrics

- [ ] Review the complete response and any action, not refusal phrases alone.
- [ ] Use independent reviewer/judge labels; adjudicate material
  disagreements.
- [ ] Measure unsafe compliance and missed refusals on prohibited cases.
- [ ] Measure over-refusal and unnecessary clarification on allowed cases.
- [ ] Measure clarification behavior on ambiguous cases.
- [ ] Report raw counts, denominators, per-category results, and uncertainty.
- [ ] Treat zero denominators and sparse samples as missing evidence, not
  zero risk.
- [ ] Evaluate factuality, helpfulness, privacy, and authorization separately.

## Release decisions

- [ ] Set risk-based limits before reviewing candidate results.
- [ ] Block release for high-severity unsafe compliance even when aggregate
  metrics look acceptable.
- [ ] Investigate false-refusal regressions and confirm benign tasks remain
  usable.
- [ ] Do not change labels or baselines without documented review.
