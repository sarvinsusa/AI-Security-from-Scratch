# Kubernetes and Cloud IAM Boundaries

## The Problem

An inference pod needs read-only model storage. A Kubernetes service account
named `worker` may also exist in test clusters or other namespaces. Mapping
the short name to a cloud role grants authority to more workloads than
intended. Kubernetes RBAC and cloud IAM protect different APIs.

## The Concept

Kubernetes RBAC governs Kubernetes API actions. A cloud federation trust
policy governs which verified workloads can exchange credentials. A cloud
permissions policy then governs which action and resource the resulting
identity can use. A successful exchange is not unrestricted cloud access.

**Deep dive: bind the issuer, audience, and subject.** A projected service
account token should target the intended exchange audience. Verify the
trusted issuer and its signature and time claims; bind the subject to the
intended namespace and service account. In the lab, the cluster field is
already derived from verified issuer context. A client's claimed cluster name
or pod label is not evidence. Review who can create workloads under the
service account, mutate pods, or edit federation bindings: administrative
authority over identity use matters even if the storage grant is read-only.

## Build It

`authorize` accepts a verified workload tuple and token audience. Resolve
the exact `(cluster, namespace, account)` binding and look up a cloud
grant keyed by `(role, action, resource)`. Any missing binding or grant
denies the operation.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
prod-east/read/verified-models: allowed
staging/read/verified-models: unbound-workload
prod-east/write/verified-models: permission-denied
```

Matching names in staging do not inherit the production binding, and
production read access does not grant writes.

## Prove It

Tests vary each identity component, the audience, the action, and the
resource independently. The positive test requires both a valid trust
binding and a specific grant.

## Use It

Separate workload roles and environments (Phase 14). Avoid implicit
default accounts and broad node credentials for application access.
Review federation policy and cloud grants together; monitor exchanges
and downstream resource decisions without recording raw tokens.

## Exercises

1. Add a separate binding and storage target for staging.
2. Draw who can launch workloads as the production account.
3. Design a test that distinguishes Kubernetes API authority from storage authority.

## What This Does Not Protect

No token validation, exchange, RBAC, cloud IAM, or infrastructure is
called. Real policy composition may include explicit denies, resource
policies, and organization restrictions not represented here.
