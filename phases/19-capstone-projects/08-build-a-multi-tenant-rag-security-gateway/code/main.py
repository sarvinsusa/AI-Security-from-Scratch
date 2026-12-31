"""Filter by tenant and ACL before ranking and emit scoped citation IDs."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    tenant: str
    chunk_id: str
    readers: frozenset[str]
    score: int
    quarantined: bool = False


def retrieve(chunks: list[Chunk], tenant: str, actor: str, limit: int) -> list[tuple[str, str]]:
    if not 1 <= limit <= 10:
        raise ValueError("limit outside retrieval budget")
    eligible = [chunk for chunk in chunks if chunk.tenant == tenant
                and actor in chunk.readers and not chunk.quarantined]
    ranked = sorted(eligible, key=lambda chunk: (-chunk.score, chunk.chunk_id))
    return [(chunk.tenant, chunk.chunk_id) for chunk in ranked[:limit]]


if __name__ == "__main__":
    readers = frozenset({"reader"})
    chunks = [Chunk("green", "foreign", readers, 99), Chunk("blue", "held", readers, 98, True),
              Chunk("blue", "allowed", readers, 8)]
    print(f"citations: {retrieve(chunks, 'blue', 'reader', 1)}")
    print(f"unapproved reader: {retrieve(chunks, 'blue', 'other', 1)}")
