"""Evaluate a candidate rollback using trusted restore-drill evidence."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Drill:
    verified_bundle: str
    schema: int
    age_minutes: int
    restore_minutes: int
    smoke_passed: bool


def review(bundle: str, schema: int, drill: Drill) -> str:
    if drill.verified_bundle != bundle:
        return "wrong-bundle"
    if drill.schema != schema:
        return "schema-mismatch"
    if not 0 <= drill.age_minutes <= 15:
        return "recovery-point"
    if not 0 <= drill.restore_minutes <= 30:
        return "recovery-time"
    if not drill.smoke_passed:
        return "smoke-failed"
    return "eligible"


if __name__ == "__main__":
    for label, drill in (
        ("meets targets", Drill("bundle-7", 3, 15, 30, True)),
        ("stale snapshot", Drill("bundle-7", 3, 16, 12, True)),
        ("incompatible schema", Drill("bundle-7", 2, 2, 10, True)),
    ):
        print(f"{label}: {review('bundle-7', 3, drill)}")
