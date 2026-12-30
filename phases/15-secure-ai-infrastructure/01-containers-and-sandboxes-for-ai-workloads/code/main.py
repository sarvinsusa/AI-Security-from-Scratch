"""Evaluate a local profile for running a single-purpose inference worker."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Worker:
    uid: int = 10001
    privileged: bool = False
    read_only_root: bool = True
    host_mounts: tuple[str, ...] = ()
    memory_mib: int = 512


def review(worker: Worker) -> tuple[str, ...]:
    checks = (
        (worker.uid <= 0, "non-root-required"),
        (worker.privileged, "privileged-mode"),
        (not worker.read_only_root, "writable-root"),
        (bool(worker.host_mounts), "host-mount"),
        (not 0 < worker.memory_mib <= 1024, "memory-limit"),
    )
    return tuple(reason for failed, reason in checks if failed)


if __name__ == "__main__":
    for label, worker in (
        ("baseline", Worker()),
        ("debug", Worker(uid=0, privileged=True)),
        ("uncapped", Worker(host_mounts=("/models",), memory_mib=0)),
    ):
        print(f"{label}: {', '.join(review(worker)) or 'profile satisfied'}")
