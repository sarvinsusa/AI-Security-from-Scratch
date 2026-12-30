# Review Model Service Egress

- Deny direct egress by default and scope the trusted broker by workload.
- Verify exact canonical destination, scheme, port, and connection address.
- Bind policy to the actual dial and check TLS identity for the intended host.
- Recheck redirects or disable them; account for alternate transports and proxies.
- Test valid, mixed, empty, and out-of-policy resolver results.
