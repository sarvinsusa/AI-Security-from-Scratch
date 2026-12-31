# Authorize and Dispatch One Exact Tool Action

Implement `issue_approval` and `dispatch_once`. Bind the full call, verify
permission and resource, atomically consume the receipt, and persist the
idempotent result. A duplicate returns the result without a second side effect.

Complete stages 1 and 2 first. Review request-bound approvals and bounded
retries before starting. Work in the initialized learner workspace.

1. Bind the approval to the canonical call, nonce, and expiry. Deny before
   invoking the synthetic operation if permission, resource, or approval fails.
2. Persist receipt use and the result. Demonstrate that an identical valid
   retry returns the result and does not invoke the synthetic operation again.
3. Implement `reconcile_dispatch(operation_id, lookup, retry)` as a separate
   recovery exercise. The caller has already rechecked authority and scoped
   the operation ID. Consult a trusted downstream ledger before retrying.

| Trusted lookup result | Recovery decision |
| --- | --- |
| `("committed", receipt)` with a nonempty receipt | Return the existing receipt without retrying |
| `("not-run", None)` with verified absence | Retry under the same ID; report committed only if a receipt comes back |
| `("unknown", None)` | Return `("manual-review", None)`; do not retry or mark complete |

For example, operation `op-1` commits and the reply times out before the
caller records success. The lookup returns the existing receipt; the recovery
path does not call `retry`. A retry returning no receipt requires manual
review. An unavailable ledger is **unknown**, not proof
that nothing ran. Invalid evidence should raise `ValueError`.

From the repository root, run the cumulative grader:

```bash
python3 scripts/project_test.py secure-agent-capstone --stage 3 --path learning-artifacts/secure-agent-capstone
```

Passing shows that denied calls never reach the fixture operation, ordinary
duplicates return the saved result, and recovery neither repeats an observed
commit nor silently clears an unresolved operation. The SQLite dispatch
fixture cannot atomically commit an external effect and its local receipt.
A real downstream retry must itself be idempotent under the same scoped ID;
verified absence is not a substitute for that guarantee.
