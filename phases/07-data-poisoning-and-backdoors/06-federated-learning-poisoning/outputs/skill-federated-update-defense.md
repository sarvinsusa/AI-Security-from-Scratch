# Federated Update Poisoning Checklist

- [ ] Authenticate client identities and constrain enrollment/participation.
- [ ] Treat submitted updates and client-supplied weights as untrusted.
- [ ] Apply server-owned per-client norm clipping before aggregation.
- [ ] Compare mean, clipping, and robust aggregators against realistic threat assumptions.
- [ ] Track malicious participation fraction, Sybil risk, and correlated updates.
- [ ] Evaluate candidate models on trusted held-out data before release.
- [ ] Record round, client cohort, aggregator, bounds, and model version.
- [ ] Document what secure aggregation hides and which controls remain possible.
- [ ] Do not treat clipping, median aggregation, or client authentication as proof of honesty.
