# Review Inbound Callback Verification

- Use the protocol's documented authentication and transport rules.
- Persist expected sender, channel, operation ID, and expiry before dispatch.
- Scope delivery identity to the sender/channel; distinguish it from operation identity.
- Reject mismatched or expired submissions without consuming valid pending work.
- Deduplicate and consume the operation in one durable transaction.
- Test authorized completion, retries, a new delivery ID for the same operation, and context mismatches.
