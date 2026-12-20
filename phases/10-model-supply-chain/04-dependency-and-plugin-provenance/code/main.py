"""Check locked dependency origins and plugin capabilities without network access."""
import re
from dataclasses import dataclass


def normalize(name):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9._-]+", name):
        raise ValueError("invalid package name")
    return re.sub(r"[-_.]+", "-", name).lower()


@dataclass(frozen=True)
class Dependency:
    name: str
    version: str
    source: str
    sha256: str
    dependencies: tuple


@dataclass(frozen=True)
class Plugin:
    name: str
    source: str
    sha256: str
    capabilities: frozenset


def review(dependencies, plugins, approved_names, approved_sources, plugin_policy):
    failures, names = [], {}
    for package in dependencies:
        normalized = normalize(package.name)
        if normalized in names:
            failures.append(f"{package.name}: normalized-name collision")
        names[normalized] = package
        if package.version in ("", "*", "latest") or any(c in package.version for c in "<>~=,*"):
            failures.append(f"{package.name}: version must be exact")
        if package.source not in approved_sources:
            failures.append(f"{package.name}: source is not approved")
        if not re.fullmatch(r"[0-9a-f]{64}", package.sha256):
            failures.append(f"{package.name}: missing content digest")
        if normalized not in approved_names:
            failures.append(f"{package.name}: package is not approved")
    for package in dependencies:
        for child in package.dependencies:
            try:
                exists = normalize(child) in names
            except ValueError:
                exists = False
            if not exists:
                failures.append(f"{package.name}: unresolved dependency {child}")
    seen_plugins = set()
    for plugin in plugins:
        if plugin.name in seen_plugins:
            failures.append(f"{plugin.name}: duplicate plugin")
        seen_plugins.add(plugin.name)
        policy = plugin_policy.get(plugin.name)
        if policy is None or plugin.source != policy["source"]:
            failures.append(f"{plugin.name}: unapproved plugin source")
        elif not plugin.capabilities <= policy["capabilities"]:
            failures.append(f"{plugin.name}: capabilities exceed reviewed grant")
        if not re.fullmatch(r"[0-9a-f]{64}", plugin.sha256):
            failures.append(f"{plugin.name}: missing content digest")
    return failures


if __name__ == "__main__":
    digest = "a" * 64
    deps = [Dependency("safe-runtime", "2.4.1", "https://packages.example.test", digest, ())]
    policy = {"reporter": {"source": "https://plugins.example.test/reporter", "capabilities": frozenset({"read-report"})}}
    plugin = Plugin("reporter", policy["reporter"]["source"], digest, frozenset({"read-report"}))
    print("approved fixture:", "PASS" if not review(deps, [plugin], {"safe-runtime"},
          {"https://packages.example.test"}, policy) else "FAIL")
    expanded = Plugin("reporter", plugin.source, digest, frozenset({"read-report", "network"}))
    print("expanded plugin grant:", review(deps, [expanded], {"safe-runtime"},
          {"https://packages.example.test"}, policy)[0])
