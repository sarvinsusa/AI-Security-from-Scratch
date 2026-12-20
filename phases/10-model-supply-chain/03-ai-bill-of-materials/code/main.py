"""Build and validate a small AI bill of materials from fixed components."""
import hashlib


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build_bom(components):
    identifiers = [item["id"] for item in components]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("component IDs must be unique")
    known = set(identifiers)
    bom = []
    for item in components:
        required = {"id", "name", "version", "kind", "license", "supplier", "bytes", "dependencies"}
        if (set(item) != required
                or any(not isinstance(item[key], str) or not item[key]
                       for key in ("id", "name", "version", "kind", "supplier", "license"))
                or not isinstance(item["dependencies"], (list, tuple))
                or any(not isinstance(dependency, str) for dependency in item["dependencies"])):
            raise ValueError("component schema or identity is invalid")
        if any(dependency not in known or dependency == item["id"] for dependency in item["dependencies"]):
            raise ValueError(f"{item['id']}: unknown or self dependency")
        if len(item["dependencies"]) != len(set(item["dependencies"])):
            raise ValueError(f"{item['id']}: duplicate dependency")
        if not isinstance(item["bytes"], bytes):
            raise ValueError(f"{item['id']}: bytes must be immutable bytes")
        bom.append({key: item[key] for key in ("id", "name", "version", "kind", "license", "supplier", "dependencies")}
                   | {"sha256": digest(item["bytes"])})
    return {"format": "AI-BOM-1", "components": bom}


if __name__ == "__main__":
    items = [
        {"id": "weights", "name": "risk-model", "version": "1.2", "kind": "model",
         "license": "LicenseRef-Internal", "supplier": "team-ml", "bytes": b"synthetic weights",
         "dependencies": ["tokenizer"]},
        {"id": "tokenizer", "name": "wordpiece-vocab", "version": "3", "kind": "tokenizer",
         "license": "CC-BY-4.0", "supplier": "approved-vendor", "bytes": b"synthetic vocab",
         "dependencies": []},
        {"id": "training-data", "name": "risk-fixture", "version": "2026-01", "kind": "dataset",
         "license": "LicenseRef-Internal", "supplier": "team-data", "bytes": b"synthetic rows",
         "dependencies": []},
    ]
    for component in build_bom(items)["components"]:
        print(f"{component['kind']}: {component['name']}@{component['version']} sha256={component['sha256'][:12]}")
