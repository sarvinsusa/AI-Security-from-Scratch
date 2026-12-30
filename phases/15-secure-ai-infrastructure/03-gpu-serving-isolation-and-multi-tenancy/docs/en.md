# GPU Serving Isolation and Multi-Tenancy

## The Problem

Batching requests across tenants can improve accelerator utilization, but
capacity accounting is not a confidentiality boundary. Requests may share
device memory allocators, a model process, a scheduler, or caches. A tenant
can also consume enough memory to disrupt service for everyone else.

## The Concept

Classify data and workload sensitivity before placement. Shared pools can
serve approved classes; stronger separation can require dedicated devices
and possibly separate nodes. Hardware partitions and time slicing have
different isolation properties. Verify the guarantees of the device,
driver, and runtime actually deployed rather than inferring them from
the word *partition*.

**Deep dive: charge the expected peak, not just loaded weights.** For a
standard attention implementation, an approximate per-sequence KV cache
size is `2 × layers × KV heads × head dimension × cached tokens × bytes
per element`. The factor of two is for keys and values. Batching multiplies
the active sequence contribution; allocator overhead, padding, workspaces,
and fragmentation affect the real peak. Enforce tenant quota independently
of available device memory. Bind reuse of tenant-specific state to tenant
and model revision, and control residual state and error output when a
device or worker is reassigned.

## Build It

The trusted placement request specifies a tenant, sensitivity, current usage,
quota, and positive memory estimate. The checker verifies pool ownership,
requires a dedicated pool for sensitive work, then tests both `used + needed
<= limit` and `needed <= free_mib`. An eligible request still needs an atomic
reservation before dispatch.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
shared batch: eligible
shared sensitive: dedicated-required
dedicated sensitive: eligible
oversized batch: tenant-quota
```

Dedicated placement changes the sensitive decision. Free capacity in the
shared pool does not override a tenant quota.

## Prove It

Tests cover exact fit, foreign dedicated placement, required isolation,
separate quota and capacity denials, and invalid negative estimates.

## Use It

Verify actual placement against scheduler and device inventory, reserve
capacity atomically, and reconcile after job failure or cancellation.
Monitor saturation and rejected admissions per pool without exposing
one tenant's sensitive activity to others. Document what may share a
device, a host, a model process, and each class of cache.

## Exercises

1. Estimate KV memory for two different context limits.
2. Test quota exhaustion with free capacity still available.
3. Specify cleanup and verification when a dedicated worker is reassigned.

## What This Does Not Protect

No accelerator is used. The fixture does not reserve memory, enforce
device isolation, erase VRAM, or prevent shared-resource side channels.
The sensitivity flag and usage are trusted inputs, not client assertions.
