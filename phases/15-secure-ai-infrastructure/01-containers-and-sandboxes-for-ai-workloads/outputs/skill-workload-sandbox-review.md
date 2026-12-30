# Review AI Workload Sandboxing

- Verify the effective process identity, capabilities, system-call policy, and runtime.
- Reject privileged workloads and broad host or device mounts.
- Mount verified model artifacts read-only; bound writable scratch separately.
- Enforce memory, CPU, and process budgets and inspect runtime evidence.
- Review sidecars, init containers, injected defaults, and higher-risk workloads separately.
