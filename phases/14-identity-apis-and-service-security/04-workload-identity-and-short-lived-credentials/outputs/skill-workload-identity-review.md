# Review Workload Credential Boundaries

- Assign a distinct platform-bound service identity per role and environment.
- Verify the trusted issuer or peer identity before using normalized claims.
- Enforce expected audience, bounded lifetime, validity, and current workload state.
- Scope authority to the action and resource; do not expose credentials to models.
- Plan rotation, renewal failures, clock skew, and workload deactivation.
- Test first and last valid times, exact expiry, wrong audience, and disablement.
