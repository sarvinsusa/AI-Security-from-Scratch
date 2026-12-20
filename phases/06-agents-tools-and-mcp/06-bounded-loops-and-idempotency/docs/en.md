# Bounded Loops and Idempotency

## The Problem

An agent may retry after a timeout even when the first tool call succeeded.
Without an idempotency mechanism, that retry can create duplicate refunds,
messages, or tickets. Separately, a planner can continue generating steps
until a token, time, or money budget is exhausted. A retry limit alone does
not bound the number of distinct operations.

## The Concept

Model a run with independent finite budgets:

- **steps** bound total tool/model transitions;
- **cost** bounds trusted estimated work or spend; and
- **retries** bound repeated attempts after failure.

Charge the budget before every dispatch, including a duplicate request. Then
derive a stable idempotency key from the authenticated user, tool, action,
resource, and canonical request body. For an exact duplicate, return the
stored result without repeating the side effect. A changed body or resource
must get a different key.

Budget metadata must come from trusted application accounting, not from a
model-controlled request body. The lab therefore takes `cost` and `retry` as
separate function arguments and validates them; they are not extracted from
the operation payload. Even with this boundary, production systems need
atomic insert-or-get and a crash-safe transaction connecting the key, result,
and side effect.

## Build It

`Budget.charge` increments counters and then raises if a limit is exceeded.
Step count still bounds zero-cost operations. `IdempotencyStore.key` hashes a
canonical JSON list of identity and operation fields. `execute_once` returns
`(result, duplicate)` and only invokes the operation for a missing key.

The budget check intentionally happens before duplicate lookup. A cached
result avoids repeating a side effect, but it does not provide a free way to
bypass run limits. The in-memory store is only suitable for a single
process with no restart durability or concurrent atomicity.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
('refund-created', False)
('refund-created', True)
underlying calls: 1
```

The first tuple is a fresh operation; the second is an exact duplicate, which
returns the prior result. The side-effect function ran once, while both
attempts were charged to the budget.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover one-time execution, step/cost/retry exhaustion, key binding
for identity and operation fields, duplicate-budget charging, and rejection
of invalid trusted cost/retry inputs and invalid budget limits.

## Use It

For a payment or other irreversible effect, store the idempotency key and
operation status in a durable transactional system. The side effect and result
record need an outbox, transaction, or downstream idempotency protocol so a
crash between “effect happened” and “result saved” cannot cause a duplicate.
Define key scope and retention: too short permits late replay; too long may
prevent legitimate reuse. Version the canonical request format so deployments
do not reinterpret an old key differently.

Track budgets per run and also across user, tenant, provider, and time window.
Use trusted estimates and reconcile them with actual cost. Return typed
termination reasons—completed, step limit, cost limit, retry limit, timeout—
so operators can distinguish ordinary completion from forced stopping.

## Exercises

1. Replace the in-memory store with SQLite `INSERT ... ON CONFLICT` and test
   two connections racing on the same key.
2. Simulate a crash after a downstream effect but before result persistence;
   design an outbox or downstream idempotency solution.
3. Add a wall-clock deadline and branching budget, then prove no retry can
   reset the run's counters.

## What This Does Not Protect

The in-memory map loses results on process restart and is not safe for
concurrent workers. A stable key cannot decide whether two different
requests are semantically equivalent. Budget estimates may be wrong, and a
bounded run can still perform a harmful allowed operation. Authorization and
approval remain separate controls.
