# Review Accelerator Placement

- Classify tenant data before choosing a shared or dedicated placement tier.
- Verify actual hardware, driver, and runtime isolation guarantees.
- Budget peak memory, including model state, KV cache, and workspaces.
- Reserve tenant quota and pool capacity atomically before dispatch.
- Check cache scoping and residual state when devices or workers are reassigned.
