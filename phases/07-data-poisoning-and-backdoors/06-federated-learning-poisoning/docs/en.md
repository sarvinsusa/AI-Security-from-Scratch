# Federated-Learning Poisoning

## The Problem

Federated learning keeps raw examples on clients, but each participant still
sends model updates. A malicious or compromised client can submit an
extreme, malformed, or targeted update. Averaging all updates can let one
participant dominate a round even though no raw training rows left that
device.

## The Concept

The lab compares three deterministic aggregators over synthetic two-dimensional
client updates:

- **Mean:** sums every client's vector and divides by participant count; it is
  efficient but sensitive to extreme values.
- **Per-client norm clipping:** scales any update whose L2 norm exceeds a
  server-selected bound before taking the mean.
- **Coordinate-wise median:** chooses the median independently for each
  coordinate; it resists minority extremes under suitable assumptions.

Clipping limits magnitude, not intent. A malicious update inside the norm
bound can still be targeted. The coordinate median has a finite breakdown
point: if attackers control a majority of participating identities, they can
move the result. Sybil identities and participation selection also change the
effective adversary fraction.

Secure aggregation complicates defense: it hides individual updates from the
server, reducing the ability to inspect or clip per client. Systems must
choose and document where privacy and robust aggregation are enforced; they
cannot assume both properties arise automatically.

## Build It

`validate_updates` requires a non-empty set of same-dimensional finite vectors.
`clip_update` scales a vector by `max_norm / norm` only when its L2 magnitude
exceeds the trusted bound. `clipped_mean` applies that operation per client
before averaging. `coordinate_median` provides a different robust baseline.

All vectors and bounds in the program are synthetic. A server must not accept
the norm threshold or aggregator choice from a participant's update payload.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
honest mean: (0.9400000000000001, 0.04)
poisoned mean: (17.45, -16.633333333333333)
norm-clipped mean: (0.8838333312757086, -0.08294042120484435)
coordinate median: (0.95, 0.0)
All updates are synthetic; clipping limits magnitude but does not prove honest intent.
```

One extreme vector dominates the plain mean. Clipping and the median keep this
single update from controlling the aggregate, but neither result is a proof
that all clients behaved honestly.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover the clean direction, extreme-update influence, norm bounds,
clipped-mean improvement, median behavior below and above its minority
assumption, and malformed/non-finite updates.

## Use It

Threat-model client identity, enrollment, update generation, sampling,
aggregation, and model release. Use authenticated client identities and
participation limits to reduce Sybil influence. Clip updates using a
server-owned threshold, compare multiple robust aggregators, monitor update
norms and round-level behavior, and evaluate each candidate model against a
trusted held-out set before release.

For privacy, secure aggregation may hide per-client updates; for robustness,
per-client inspection may be valuable. Explore protocols designed to combine
these properties, and state their assumptions. Record aggregator/version,
round, participation, clipping threshold, and validation outcome in the
release lineage without logging raw client data unnecessarily.

## Exercises

1. Sweep the malicious participant fraction and show where coordinate median
   stops resisting.
2. Add client weights and explain why untrusted self-reported weights allow
   an attacker to amplify influence.
3. Compare robust aggregation under secure-aggregation constraints and write
   down which party can observe each update.

## What This Does Not Protect

The lab is a low-dimensional arithmetic example, not a neural-network
federated training implementation. Norm clipping does not identify poisoned
directions, and a median can fail under a majority or correlated attacks.
Client authentication does not prove a client trained honestly. These
controls cannot guarantee privacy, robustness, or model quality without
separate protocol and evaluation evidence.
