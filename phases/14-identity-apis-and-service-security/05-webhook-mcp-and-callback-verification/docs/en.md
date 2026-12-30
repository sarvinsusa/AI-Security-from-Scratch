# Webhook, MCP, and Callback Verification

## The Problem

A service receives a completion notice for an asynchronous operation.
A valid sender is not enough to know whether the completion belongs to the
right operation, or whether the same effect has already been applied.
Transport authentication and application-level correlation are distinct.

## The Concept

For a webhook, validate authenticity using the provider's documented method
against the required bytes and metadata, before trusting the parsed fields.
For a remote MCP connection, apply authentication for the chosen
[transport](https://modelcontextprotocol.io/specification/latest/basic/transports)
and authorization at the server, including origin validation where
applicable. Bind responses to the correct session and request when a
response is expected. A session ID or a JSON-RPC request ID is not a
principal. Other callback protocols have their own verification rules:
there is no universal webhook signature for MCP.

**Deep dive: two identifiers, two invariants.** The delivery ID represents
one delivery identity within a trusted sender/channel namespace.
The correlation identifies the application operation the event may
complete. Retries can repeat a delivery ID, but two different delivery IDs
still must not complete one single-use operation twice. Store the expected
sender and channel on the pending operation before dispatch, and bound the
operation's acceptance window. In production also bind the event type and
tenant or session where relevant. Use Phase 02's replay and idempotency concepts
to distinguish transport retries from authorized application effects.

## Build It

`Event` holds previously verified identities and correlation metadata.
`accept` checks for a known delivery, looks up the pending operation, checks
sender/channel binding and exclusive expiry, and marks the delivery while
consuming that operation. A rejected event does not consume the operation.
Use `duplicate` to distinguish a known delivery without performing the
completion again.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
mcp/event-1: wrong-context
webhook/event-1: accepted
webhook/event-1: duplicate
webhook/event-2: no-pending-operation
```

The wrong-channel event does not reserve the valid webhook's delivery ID.
The accepted event consumes the pending operation; both repeat paths stop.

## Prove It

Tests check successful consumption, failed correlation without a state
change, exact expiry, duplicate delivery, and a fresh delivery ID for a
completed operation.

## Use It

Use a unique constraint for delivery identity, and a conditional state
transition for the pending operation in one durable transaction. If
completion publishes downstream work, include an outbox record in the same
transaction and make the downstream consumer idempotent. Bound deduplication
retention by documented retry and reconciliation needs, and do not reuse
correlation IDs while old events can still be accepted.

## Exercises

1. Add a wrong-sender test that proves the correct sender is still accepted.
2. Include tenant or session binding in pending state and test a mismatch.
3. Draw the crash boundary between consuming an operation and publishing work.

## What This Does Not Protect

No protocol traffic, cryptography, concurrent transaction, or external
effects are implemented. The single-process set is neither durable nor
bounded. Do not trust arbitrary JSON as an authenticated `Event`. This
single-completion state machine also does not model streaming or recurring
callbacks.
