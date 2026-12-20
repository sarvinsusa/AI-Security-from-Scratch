# Skill: Evaluate Black-Box Model Exposure

- [ ] Obtain explicit authorization and define the target interface and input scope.
- [ ] Record whether responses expose labels, probabilities, logits, or other signals.
- [ ] Enforce and log a query budget; test rejection after exhaustion.
- [ ] Separate surrogate-training queries from held-out transfer evaluation.
- [ ] Report transfer rates by class and budget; never generalize from one selected success.
