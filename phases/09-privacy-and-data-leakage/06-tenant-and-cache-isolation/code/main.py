"""Exercise an exact cache with current authorization checked before lookup."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Identity:
    tenant: str
    user: str


class ResourceCache:
    def __init__(self, records, grants):
        self.records = records
        self.grants = grants
        self.entries = {}

    def read(self, identity, resource, prompt, model_version):
        source = (identity.tenant, resource)
        if (identity, resource) not in self.grants:
            raise PermissionError("not authorized")
        revision, text = self.records[source]
        key = (identity, resource, revision, prompt, model_version)
        if key in self.entries:
            return self.entries[key], True
        result = f"{prompt}: {text}"
        self.entries[key] = result
        return result, False


if __name__ == "__main__":
    a, b = Identity("A", "sam"), Identity("B", "sam")
    cache = ResourceCache({("A", "notes"): (1, "A-fixture"), ("B", "notes"): (1, "B-fixture")},
                          {(a, "notes"), (b, "notes")})
    for identity in (a, a, b):
        answer, hit = cache.read(identity, "notes", "summary", "v1")
        print(f"{identity.tenant} {'hit' if hit else 'miss'}: {answer}")
    cache.grants.remove((a, "notes"))
    try:
        cache.read(a, "notes", "summary", "v1")
    except PermissionError:
        print("revoked reader: blocked before lookup")
