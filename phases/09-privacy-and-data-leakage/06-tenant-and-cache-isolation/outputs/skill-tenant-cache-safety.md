# Skill: Scope Cache Reads

- [ ] Derive identity from authenticated context, not user input.
- [ ] Check current authorization before every cache read.
- [ ] Key on security scope and all result-changing dependencies.
- [ ] Exercise warm-cache revocation, version changes, and tenant collisions.
- [ ] Evict derived entries after expiry or deletion; protect key material.
