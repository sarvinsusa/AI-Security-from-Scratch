# Clean-Label Poisoning

## The Problem

Label-flip defenses look for samples whose labels disagree with their source
or whose features are obvious outliers. Clean-label poisoning avoids the
first signal: submitted labels appear valid, but carefully selected examples
change how the model generalizes around a target.

The central distinction is between the **full source** that a reviewer labels
and the **representation** the model actually receives. A lossy embedding or
feature extractor can discard the cue that made the label correct. Samples
from different classes can then collide in the model's feature space.

## The Concept

The lab uses a deterministic 2D k-nearest-neighbor classifier. Clean class-0
examples cluster around `(0, 0)` and class-1 examples around `(4, 4)`. The
target feature vector is near the class-0 cluster. Synthetic poison records
have a verified class-1 label but share the target's model-visible features.
The label verification represents review of richer source evidence that the
toy feature vector omits.

Five nearby class-1 points become the nearest neighbors, flipping the target
prediction without changing any labels. A per-contributor cap limits a single
source to one accepted sample, leaving enough clean neighbors to preserve the
class-0 decision. This is only a narrow control: contributors can collude,
use multiple identities, or distribute poison across sources.

The example illustrates the distinction from lesson 01: there, labels were
deliberately flipped; here, the synthetic source labels remain correct while
the feature representation creates a targeted collision.

## Build It

`Sample` stores a stable ID, contributor, feature tuple, class, and a
trusted-review flag. `predict` validates the sample schema, computes squared
Euclidean distance, sorts by `(distance, sample_id)` for deterministic ties,
and selects the majority class among `k=3`. The fixed tie-break chooses the
lower label if votes tie.

`cap_contributions` applies an intake limit before fitting/evaluation. This
shows how one contributor's burst can be constrained; it is not a robust
aggregation algorithm and can discard legitimate data if configured poorly.
The chosen limit and contributor identity must come from trusted policy, not
from the contributor record itself.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
clean target label: 0
poison labels verified from source: True
target after clean-label cluster: 1
target after contributor cap: 0
accepted/rejected sample counts: 9/4
```

The attack changes the target prediction while the labels remain marked
verified. The cap reduces this single-source cluster and the clean target is
classified correctly again.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover clean predictions, preserved labels, target flip, cap
mitigation, a clean class-1 control, and malformed labels/features/cap values.

## Use It

Review poisoning risk at the representation boundary, not just at the raw
record. Compare raw-source evidence with the exact features used for training;
measure collisions and class-conditional density; monitor contributor
concentration; and retain trusted, source-separated evaluation examples.
Contributor quotas, deduplication, robust losses, and sample review are
complementary controls. None proves that data is clean.

Measure targeted behavior on examples selected before training and not used
to tune defenses. Track both clean utility and targeted error; an aggregate
accuracy score can hide a small affected region. Re-run these checks when
feature extraction, label policy, or sampling changes.

## Exercises

1. Change `k` and poison cluster size; chart target accuracy alongside total
   clean accuracy.
2. Split the poison across several contributors to show how simple caps can
   be evaded, then propose a quota based on trusted organizations or accounts.
3. Add a held-out source cue that is omitted from the model feature vector and
   test whether a richer adjudication step catches the collision.

## What This Does Not Protect

The `label_verified` field is a synthetic assertion, not a cryptographic
proof that the label is correct. The 2D features and one target are
illustrative, and the contributor cap assumes identities cannot be freely
created. It does not model a real embedding model, semantic similarity,
adaptive attacker, or production training pipeline. The cap can reduce
utility and is not sufficient against Sybil contributors.
