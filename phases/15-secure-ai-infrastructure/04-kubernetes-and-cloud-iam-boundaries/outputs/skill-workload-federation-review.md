# Review Kubernetes Workload Federation

- Verify issuer, audience, expiry, and exact namespace/service-account subject.
- Bind each environment separately and avoid default or node-wide credentials.
- Review who can launch workloads as the federated identity.
- Grant only required cloud actions and resource scopes.
- Test identity exchange and resource authorization independently.
