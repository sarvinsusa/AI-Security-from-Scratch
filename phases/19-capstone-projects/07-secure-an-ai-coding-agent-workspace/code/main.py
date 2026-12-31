"""Review virtual workspace destinations; never perform filesystem operations."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Target:
    requested: str
    resolved_parts: tuple[str, ...]


def review(target: Target, mode: str) -> str:
    if mode not in {"read", "write"}:
        return "unsupported-effect"
    parts = target.resolved_parts
    if (len(parts) < 3 or parts[:1] != ("workspace",) or
            any(part in {"", ".", ".."} or "/" in part or "\\" in part for part in parts)):
        return "outside-workspace"
    if parts[1] not in ({"src", "tests", "docs"} if mode == "read" else {"src", "tests"}):
        return "scope-denied"
    return "eligible"


if __name__ == "__main__":
    for mode, target in (
        ("write", Target("src/app.py", ("workspace", "src", "app.py"))),
        ("write", Target("docs/guide.md", ("workspace", "docs", "guide.md"))),
        ("read", Target("src/reference.txt", ("other", "data", "reference.txt"))),
    ):
        print(f"{mode} {target.requested}: {review(target, mode)}")
