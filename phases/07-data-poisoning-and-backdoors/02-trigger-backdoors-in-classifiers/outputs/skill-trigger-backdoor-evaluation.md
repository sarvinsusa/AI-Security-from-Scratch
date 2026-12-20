# Trigger Backdoor Evaluation Checklist

- [ ] Keep a trusted clean evaluation set separate from training and tuning.
- [ ] Measure clean accuracy and trigger success rate independently.
- [ ] Cover multiple trigger forms, placements, transformations, and targets.
- [ ] Record case counts, denominators, model version, and data snapshot.
- [ ] Investigate unusual trigger-feature and contributor concentration.
- [ ] Compare against a clean baseline and preserve reproducible training inputs.
- [ ] Test guard false positives on benign controls.
- [ ] Treat exact-marker filters as defense in depth, not general backdoor removal.
- [ ] Do not infer model cleanliness from clean accuracy or one negative probe.
