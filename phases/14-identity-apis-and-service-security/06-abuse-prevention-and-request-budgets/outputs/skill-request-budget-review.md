# Review AI Request Budgets

- Separate rate, concurrency, deadline, and total-work limits.
- Derive tenant attribution from authenticated context and share the tenant allowance.
- Propagate the original request budget to child stages and retries.
- Define cost units and atomically reserve from both counters before work starts.
- Reconcile metered work idempotently; do not refund already consumed work.
- Test exact exhaustion and verify denials leave all balances unchanged.
