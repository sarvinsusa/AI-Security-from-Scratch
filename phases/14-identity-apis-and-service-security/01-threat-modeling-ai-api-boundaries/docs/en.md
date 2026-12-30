# Threat Modeling AI API Boundaries

## The Problem

A gateway authenticates a user and allows them to ask for a report. The request
then fans out to a retriever, the model, and a tool that can publish results.
Gateway authentication proves who entered the system; it says nothing about
which reports may enter model context or whether publishing was authorized.
Draw the authorization boundaries around data and effects, not around the chat UI.

## The Concept

Model each directed edge as a caller, receiver, data class, and intended
effect. Ask which authority the receiver trusts and which fields the caller
can supply. A service principal authenticated by the retriever is not proof
that the end user can read a particular document. Likewise, model-generated
arguments are proposals, not identity or consent.

| Edge | Decision | Enforcement point |
| --- | --- | --- |
| Client → gateway | Who is calling and how much input is accepted? | Ingress |
| Gateway → retriever | Which tenant and individual objects can this user read? | Candidate selection |
| Agent → publishing tool | Is this principal authorized for this exact side effect? | Executor |

**Deep dive: threat model the negative space.** Trace errors, retries, cached
responses, batch endpoints, streaming outputs, and asynchronous completion
paths as distinct edges when they cross a different boundary. A private
network, TLS session, or process boundary is not an object-level rule. Keep
the tenant semantics explicit: a shared service with many tenants is
different from a tenant crossing that an application has actually approved.
At every edge record the source of principal, audience, tenant, resource ID,
effect, and failure disposition. Reusing Phase 00's threat-model approach,
give each edge an owner and one positive and one negative observable test.

## Build It

`Boundary` is a declarative fixture, not a live topology detector. Give every
edge caller authentication and bounded input. Add resource authorization
when it can select across tenant scopes, and require authorization and audit
when it can produce an external effect. Compute `required - controls`, sort
the gaps, and keep an empty result labeled *ready for review*, not *secure*.
Controls are additive: auditing does not substitute for authorizing.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
client -> gateway: ready for review
gateway -> retriever: resource-authorization
agent -> tool: effect-audit, effect-authorization
```

The same baseline appears on all three edges, but it only covers the ingress
fixture. The other rows point to the receivers where enforcement evidence is
missing.

## Prove It

Tests cover baseline readiness, missing baseline controls, each conditional
requirement, and a combined edge. The combined test detects a rule written as
`if ... elif ...`, which would silently skip one set of requirements.

## Use It

For each new endpoint or changed data flow, record the edge and update its
review tests. Link control names to evidence with a deployment version,
owner, and observed failure response (Phase 13). Prioritize edges carrying
sensitive data or irreversible effects and keep unresolved gaps visible.

## Exercises

1. Add a callback edge and identify the trusted source for its operation ID.
2. Model an edge that reads tenant data and writes externally; prove it needs both rules.
3. Separate an input byte limit from a post-decompression work limit.

## What This Does Not Protect

A declared control can be incorrect or disconnected from the real path. An
omitted or incorrectly labeled edge will not produce the right gaps. Review
real request traces and exercise each enforcement point; this is a checklist
for discovering obligations, not assurance that they are satisfied.
