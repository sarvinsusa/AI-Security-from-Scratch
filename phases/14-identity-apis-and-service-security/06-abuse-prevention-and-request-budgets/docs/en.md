# Abuse Prevention and Request Budgets

## The Problem

One incoming request can cause many model completions, vector queries, or
tool calls. Limiting requests per minute does not bound that fan-out, while
a per-request cap alone does not protect a shared tenant allowance across
many concurrent requests.

## The Concept

Keep three independent decisions: admission rate, concurrent work, and
cumulative work. Rate limits bound arrivals per time window; concurrency
limits bound simultaneously held resources; work budgets bound cost even
for one accepted request. Give a request a budget inherited by all child
steps, and share a separate tenant budget across that tenant's requests.
Derive tenant identity from authenticated context, not from an arbitrary
budget selector in input.

**Deep dive: reserve before side effects.** A stage's charge is in a
documented work unit, such as conservative estimated input/output tokens
or credits weighted by operation type. Compare both limits before charging
either counter: with request remaining `R`, tenant remaining `T`, and cost
`C`, admit only if `0 < C <= min(R, T)`. In concurrent systems the comparison
and deductions need one atomic reservation so two workers cannot spend the
same balance. Reserve a defensible upper bound where possible; settle from
trusted metering data using a stable reservation identifier. Do not refund
already consumed work on timeout or retry; do bound outstanding reservations
and reconcile abandoned ones.

## Build It

`reserve` takes distinct request and tenant counters and a positive cost.
The request is checked before the tenant to make denial reasons
deterministic; no counter changes on either denial. This is a fixed
allocation fixture, not a token bucket. Child stages receive the same
request counter, not a fresh allocation.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
model: reserved (tenant left=4)
child tool: request-budget (tenant left=4)
second request: tenant-budget (tenant left=4)
remaining tenant capacity: reserved (tenant left=0)
```

The model step leaves one unit in its request. The child exceeds that
allowance; a separate request has enough local units but exceeds the
remaining tenant balance. An exact fit succeeds.

## Prove It

Tests verify exact exhaustion, no partial debit on denial, inherited child
budget, shared tenant budget, invalid costs, and rejection of a single
aliased counter. The fixture checks both counters after denied calls.

## Use It

Set limits at ingress and before expensive internal actions. Bound input
size, output tokens, retries, fan-out, and deadline independently where
needed. Treat tenant-wide controls as limits, not fairness guarantees: one
actor may consume an entire tenant budget unless further isolation is added.
Use Phase 12 telemetry for reservation failures, rejected units, and
estimated versus settled cost without storing prompts or exposing other
tenants' usage.

## Exercises

1. Assign work units to an embedding call and a bounded tool action.
2. Design an idempotent settlement record for a timed-out request.
3. Specify separate responses for per-request exhaustion and a replenishing rate limit.

## What This Does Not Protect

This single-threaded fixture has no time windows, concurrency control,
distributed accounting, metered settlement, or guarantee of fairness. If
cost estimates systematically undercount, the real work is not bounded by
these counters. Validate estimates and enforce hard execution limits.
