# Network Egress and Domain Controls

## The Problem

An inference service needs one model registry. If it can initiate arbitrary
connections, the registry requirement turns into general network ability.
Checking only an application-supplied URL is insufficient: name resolution,
redirects, and proxy behavior affect the actual destination.

## The Concept

Use default-deny network policy and a narrowly scoped egress broker. For a
named HTTPS service, validate canonical host, scheme, and port against
server-side policy. Constrain the address used for the connection, and
still perform normal TLS identity verification for the intended host.
Network reachability and authenticated peer identity answer different questions.

**Deep dive: keep validation attached to the connection.** A trusted resolver
may return multiple IPv4 or IPv6 candidates. A successful policy check on
one address says nothing about other addresses a transport might select.
Either constrain all candidates or have the broker connect only to a vetted
address without a second uncontrolled resolution; preserve the original
hostname for TLS. Apply policy again to redirect destinations or disable
redirects. Account for proxies, alternate transports, and connection reuse
in the enforcement path. A DNS allowlist is not a general substitute for
network enforcement and peer authentication.

## Build It

Accept a canonical host, port, and final address records as inert inputs.
The toy policy pins `models.example:443` to a documentation-only CIDR.
No resolution, a parse failure, or any address outside the range is a
denial. This deliberately strict policy rejects a mixed candidate set.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
models.example 192.0.2.5: allowed
telemetry.example 192.0.2.5: destination-denied
models.example 192.0.2.5, 198.51.100.7: address-denied
```

An approved address does not approve another hostname. An approved
hostname does not approve every answer associated with it.

## Prove It

Tests exercise exact host and port, a valid multi-address result, mixed
records, empty resolution, and invalid addresses. The mixed fixture catches
an implementation that uses `any` rather than requiring every candidate.

## Use It

Route model downloads and connector traffic through distinct workload
policies. Log the effective destination and policy result with bounded
metadata, not credentials or full user URLs. For providers with changing
addresses, use an owned update mechanism or an identity-aware gateway
instead of broad exceptions to a static CIDR policy.

## Exercises

1. Add a second allowed service with a separate network.
2. Add an IPv6 policy fixture and test IPv4/IPv6 mismatch.
3. Draw a redirect flow and label where the next destination is verified.

## What This Does Not Protect

The function does not parse URLs, resolve DNS, open sockets, verify TLS,
configure a proxy, or prevent direct connections. An allowed service may
still be inappropriate for particular data; apply data and action policy
separately.
