# OAuth and Delegated Identity for Agents

## The Problem

A reporting assistant acts for an analyst. The analyst may read a report
without authorizing publication. The agent may also run automated jobs as
itself. Collapsing these two identities makes audits ambiguous and makes it
easy to apply a broad service permission where a narrow user grant is needed.

## The Concept

OAuth delegates access: an authorization server issues authority, a client
uses it, and a resource server enforces it. The subject identifies whose
authority is delegated; the actor identifies which service is acting for
that subject. Audience limits where the credential is accepted, scopes
describe actions it carries, and expiration bounds its validity.

**Deep dive: identity is not authorization.** An ID token is for the
authentication client, not a substitute for a resource server access token.
Scopes are typically not object permissions. For example, `read` for the
reports service is necessary but insufficient to read a particular tenant's
report. Audience, identity, scope, freshness, and current object policy are
separate predicates; one cannot compensate for another.

In production, use an established OAuth client and resource-server adapter.
For interactive clients, authorization code with PKCE binds the code to the
client's original flow; exact redirect registration and state validation
serve different purposes. Where a provider supports [OAuth token
exchange](https://www.rfc-editor.org/rfc/rfc8693), request a downstream
audience and least authority instead of forwarding the ingress credential.
Actor identity must come from the provider's supported delegation semantics
and trusted caller context; do not assume every token has an `act` claim.
For JWTs validate signature, trusted issuer, token profile, audience, and
time using the adapter. Opaque tokens require trusted introspection or the
provider's equivalent. See [OAuth Security BCP](https://www.rfc-editor.org/rfc/rfc9700).

## Build It

`Delegation` is the normalized output of a hypothetical verified-token
adapter, not a token parser. `authorize` matches audience, subject and actor,
then checks `now < expires_at` and a single server-defined action's scope.
The handler must derive the required scope from the operation and caller
identities from verified context, never from model arguments.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
read at 59: allowed
publish at 59: missing-scope
read at 60: expired
```

The actor and audience are unchanged across all three requests. Publication
lacks its own authority, and previously allowed reading stops at expiry.

## Prove It

Tests change one decision input at a time: wrong audience, either wrong
principal, an ungranted action, and the exact expiration tick. The valid read
proves this is not a deny-all gate.

## Use It

Resolve credentials outside the model and give it only a capability handle
or a structured tool result. Log bounded subject/actor pseudonyms, audience,
the policy decision and a correlation ID, not bearer tokens. Enforce
per-resource authorization at the final service even after a grant passes.

## Exercises

1. Add a different service with the same scope string; ensure grants remain audience-bound.
2. Define a scope table for two actions and a separate object policy for each.
3. Document how revocation affects held grants, cached decisions, and active workflows.

## What This Does Not Protect

No signatures, issuance, PKCE flow, revocation, transport, clock skew, or
proof of possession are implemented. A valid bearer grant can still be used
by whoever holds it unless an appropriate sender constraint is in place.
Do not construct `Delegation` from unauthenticated request data.
