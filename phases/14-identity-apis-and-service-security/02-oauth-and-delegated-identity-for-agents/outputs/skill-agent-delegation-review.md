# Review Delegated Agent Identity

- Distinguish the represented user, acting client, and target resource server.
- Validate the access token with a trusted adapter and provider-specific token profile.
- Require the downstream audience and action-specific scope; do not forward a broader ingress credential.
- Verify exact object rights independently of the scope and check expiration on use.
- Keep credentials out of model input, tool output, and audit logs.
- Test valid delegation and deny wrong actor, subject, audience, scope, and expiry.
