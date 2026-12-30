# Workload Identity and Short-Lived Credentials

## The Problem

A report worker needs a storage credential. Sharing one long-lived API key
across environments makes rotation and attribution difficult. Removing a
deployment does not revoke a key that was copied elsewhere.

## The Concept

Workload identity binds a service principal to platform-verified deployment
properties. A trusted issuer uses that binding to issue credentials for a
specific resource or peer. For instance, a platform may attest a service
account and map it to a workload identity; the resource server validates the
credential using the configured trust domain. This identity is not the
delegated end-user identity from the OAuth lesson.

**Deep dive: validity and revocation solve different problems.** The lab
enforces `0 < expires_at - issued_at <= 60` and
`issued_at <= now < expires_at`. The first predicate constrains what the
issuer can ask this service to accept, and the second checks whether this
ticket is usable now. A ticket with a future issuance time passes the
lifetime predicate but not the validity predicate. A deactivated workload
fails even with a valid window, provided the receiver has current registry
state. That freshness guarantee matters during outages and caches.

Short lifetime reduces the post-issuance exposure window but does not make
bearer credentials confidential or nontransferable. Sender-constrained
credentials or mutual TLS can bind usage to possession of a key; a valid
peer identity still requires per-action authorization. Design credential
renewal before expiry, bound clock skew explicitly, and do not continue on
an expired credential when renewal fails.

## Build It

`Ticket` holds normalized, previously verified claims. `review` intersects
them with a trusted active-workload registry and the receiver's configured
audience. It rejects wrong workload state, wrong audience, overlong lifetime,
and times outside the interval. The 60-tick ceiling is a teaching policy,
not a recommendation for all services.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
tick 100, active=True: allowed
tick 159, active=False: inactive-workload
tick 160, active=True: outside-validity
```

The second line demonstrates a policy change before expiry. The last line
uses active registry state to isolate the effect of the exclusive deadline.

## Prove It

Tests check both ends of the window, an overlong and zero-length ticket,
disabled workloads, and a different audience. Comparing the last valid
tick to the expiration tick detects an off-by-one implementation.

## Use It

Give separate workload identities to worker roles and environments. Keep
keys out of model-visible content, isolate credential adapters, and test
rollover and deactivation with the same audience and policy configured in
production. Monitor issuance failures and disabled-identity traffic without
recording raw credentials.

## Exercises

1. Map staging and production identities to different downstream audiences.
2. Define how to bound stale registry lookups without silently failing open.
3. Distinguish key rotation, workload deactivation, and per-object revocation in a runbook.

## What This Does Not Protect

No attestation, signature validation, platform integration, clock
synchronization, or replay controls are included. A compromised active
workload still has its granted authority. Restrict privileges and pair
identity verification with resource authorization and auditing.
