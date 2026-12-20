# Cross-Agent Delegation

## The Problem

Multi-agent systems often pass tasks from a planner to a specialist. Copying
the entire parent context or credential set into a child creates privilege
amplification, loses the origin user, and makes it hard to revoke or audit the
delegated action. A child may also be tricked into acting for a different
tenant or calling an unregistered agent.

## The Concept

Delegation should be monotonic attenuation:

`child authority = parent authority ∩ requested authority`

The delegated record carries the original user and tenant, an exact target,
the reduced scope set, and an incremented hop count. The issuer authenticates
those fields with HMAC. The receiving agent checks that it is the intended
target and verifies the token before using the delegated identity.

The token is authenticated, not encrypted. Anyone who receives it can read
the embedded user, tenant, target, scopes, and hop. Treat it as sensitive
authorization material; transport it securely and keep its lifetime short.
The teaching implementation has no expiry or replay store, so its HMAC alone
does not make it safe to reuse indefinitely.

## Build It

`delegate` first checks target registration and the parent's hop limit, then
intersects requested scopes with the principal's existing scopes. An empty
intersection is denied. The HMAC binds origin user, tenant, target, sorted
scopes, and resulting hop. `receive` checks the target name and signature
before reconstructing the attenuated principal.

The signing secret is now an explicit required argument rather than a
development-key default. The demo uses a clearly labeled local-only key;
production keys must come from a trusted issuer/secret-management boundary.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
Principal(user='alice', tenant='acme', scopes=frozenset({'docs:read'}), hops=1)
```

The parent has `docs:read` and `files:read`, but requests only `docs:read` for
the registered `summarizer`. The receiver sees Alice and tenant `acme`, but
not the parent's broader file capability.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover scope attenuation, empty or unauthorized scope requests,
unregistered targets, wrong-agent use, hop exhaustion, tampered fields, and
wrong signing keys.

## Use It

Use short-lived tokens from a trusted issuer. Bind an audience/target, issuer,
subject, tenant, scopes, hop budget, expiry, request ID, and unique token ID.
Each receiving service must verify the signature, audience, expiry, tenant,
and current resource authorization. If single use is required, persist token
IDs atomically. Never forward a parent's raw API key or broad bearer token to
a child; exchange it for a narrower credential scoped to that receiver.

Record a minimal delegation chain so operators can trace the origin without
copying prompts or credentials. Decide how revocation works for in-flight
tasks and how a child reports completion or denial to the parent.

## Exercises

1. Add an expiry and token ID, then test expired and replayed delegations.
2. Add an operation-count or cost budget and ensure each hop can only reduce
   it.
3. Model a three-agent chain and verify that no child regains scope removed
   at an earlier hop.

## What This Does Not Protect

HMAC does not provide confidentiality, revocation, key rotation, or
distributed replay prevention. A valid delegated task can still be harmful
or unauthorized for a particular resource. Each tool must enforce
resource-level policy independently. The demo's fixed key is only a local
fixture and is not suitable for deployment.
