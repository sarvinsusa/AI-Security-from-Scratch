"""Capture immutable metadata about synthetic evidence bytes."""

from dataclasses import dataclass
from hashlib import sha256

SOURCES = frozenset({"prompt", "tool", "gateway"})


@dataclass(frozen=True)
class Exhibit:
    incident: str
    source: str
    record_id: str
    size: int
    digest: str


def capture(incident: str, source: str, record_id: str, body: bytes) -> Exhibit:
    if not incident or not record_id or source not in SOURCES:
        raise ValueError("invalid exhibit identity")
    return Exhibit(incident, source, record_id, len(body), sha256(body).hexdigest())


def verify(manifest: Exhibit, incident: str, source: str, record_id: str, body: bytes) -> bool:
    return manifest == capture(incident, source, record_id, body)


if __name__ == "__main__":
    for source, body in (("prompt", b"fixture: prompt"), ("tool", b"fixture: tool"),
                         ("gateway", b"fixture: gateway")):
        manifest = capture("INC-42", source, "r1", body)
        print(f"{source}: {manifest.size} bytes, verified={verify(manifest, 'INC-42', source, 'r1', body)}")
    print(f"changed gateway: verified={verify(manifest, 'INC-42', 'gateway', 'r1', b'fixture: Gateway')}")
