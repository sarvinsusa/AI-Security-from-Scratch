"""Admit requests to synthetic device pools using tier, placement, and quota."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Pool:
    dedicated_to: str | None
    free_mib: int


def admit(pool: Pool, tenant: str, sensitive: bool, used: int, limit: int, needed: int) -> str:
    if not tenant or needed <= 0 or used < 0 or limit < 0:
        return "invalid-allocation"
    if pool.dedicated_to is not None and pool.dedicated_to != tenant:
        return "wrong-tenant"
    if sensitive and pool.dedicated_to is None:
        return "dedicated-required"
    if used + needed > limit:
        return "tenant-quota"
    if needed > pool.free_mib:
        return "pool-capacity"
    return "eligible"


if __name__ == "__main__":
    for label, pool, sensitive, needed in (
        ("shared batch", Pool(None, 4096), False, 1024),
        ("shared sensitive", Pool(None, 4096), True, 1024),
        ("dedicated sensitive", Pool("blue", 4096), True, 1024),
        ("oversized batch", Pool(None, 4096), False, 3072),
    ):
        print(f"{label}: {admit(pool, 'blue', sensitive, 1024, 3072, needed)}")
