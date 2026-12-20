# MCP Capability Boundaries

## The Problem

An MCP server can advertise tools and argument schemas, but discovery is not
authorization. A malicious or compromised server could add a destructive
tool, weaken a required scope, or label a sensitive operation as harmless.
If the client treats those claims as its policy, connecting a server grants
that server authority over the client.

## The Concept

Keep three trust domains separate:

- The **server manifest** describes what the remote server advertises.
- The **client policy** pins the allowed server, tool names, argument
  contracts, scopes, and side-effect classes.
- The **authenticated principal** supplies caller scopes from trusted
  application identity.

The client policy is authoritative. The server's advertised contract must
match the client-pinned contract; it cannot downgrade a required scope or
side-effect classification. After identity and allowlist checks, the lab
validates the argument keys against the pinned contract, rejects nested
objects/lists, and checks that the required caller scope exists.

This lesson's schema is deliberately small: it checks exact top-level field
names and rejects nested JSON, but it does not yet constrain each scalar's
type, string size, or semantic validity. A production schema needs those
checks too. Even a perfectly validated shape does not authorize a resource
identifier by itself.

## Build It

`ToolContract`, `ServerManifest`, and `ClientPolicy` are distinct records. The
client keeps the expected contract for each enabled tool. `authorize` denies
when the server identity differs, the tool is not allowlisted, the server's
advertisement differs from the client pin, caller scope is missing, the
side-effect class is not recognized, or the arguments do not match.

The security invariant is: changing discovery data cannot add a client
capability. Updating a manifest therefore requires an explicit client policy
review and deployment, not just a remote server restart.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
(True, 'ok')
(False, 'server or tool is not allowlisted')
(False, 'server contract differs from trusted client policy')
```

The cases show an allowed search, an unallowlisted delete, and a search whose
advertised contract has changed. The last case is denied even though the
server keeps the same name and the caller has the read scope.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Seven tests check the allowed contract, denied unallowlisted tool, server
identity mismatch, missing caller scope, malformed or nested arguments,
malicious contract downgrade, and unsupported side-effect claims.

## Use It

Pin server identities and tool contracts in deployment configuration or a
signed manifest. Map scopes to authenticated users and resource ownership in
the host application. Treat server descriptions, tool names, and output
schemas as untrusted metadata until compared with client policy. Require the
approval workflow from lesson 02 for sensitive actions, and apply resource
authorization again inside the operation that performs the side effect.

For version upgrades, review contract diffs, test a fixed set of allowed and
denied calls, and deploy policy changes deliberately. Constrain JSON bytes,
nesting depth, scalar types, and argument semantics before forwarding a call.
Protect transport credentials and verify the server identity at the
connection layer; a pinned tool schema does not authenticate a network peer.

## Exercises

1. Add a client-pinned schema for scalar types and maximum lengths; reject
   `{"query": 7}` even when the field name is correct.
2. Add resource ownership rules so a caller with `docs:read` cannot fetch
   every document ID.
3. Pin a manifest version/digest and design an explicit review process for
   rotating it.

## What This Does Not Protect

A trusted server implementation can still be compromised, buggy, or
misleading. The lab has no MCP transport, authentication handshake, remote
execution, schema-version negotiation, or resource-level authorization. A
client-pinned contract limits the exposed capability but does not make the
server's result trustworthy. Validate tool results as untrusted input on the
next model turn.
