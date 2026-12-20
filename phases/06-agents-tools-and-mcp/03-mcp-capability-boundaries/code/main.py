"""Evaluate MCP tool exposure from a client-owned allowlist, never from server claims."""
from dataclasses import dataclass
import json


@dataclass(frozen=True)
class ToolContract:
    name: str
    required_scope: str
    side_effect: str
    fields: frozenset


@dataclass(frozen=True)
class ServerManifest:
    server_id: str
    tools: dict


@dataclass(frozen=True)
class ClientPolicy:
    server: str
    allowed_tools: frozenset
    contracts: dict


def parse_arguments(contract, text):
    try:
        arguments = json.loads(text)
    except ValueError as error:
        raise ValueError("arguments must be JSON") from error
    if not isinstance(arguments, dict) or set(arguments) != set(contract.fields):
        raise ValueError("argument fields do not match the contract")
    if any(isinstance(value, (dict, list)) for value in arguments.values()):
        raise ValueError("nested arguments are not allowed")
    return arguments


def authorize(server, policy, tool_name, arguments, caller_scopes):
    if policy.server != server.server_id or tool_name not in policy.allowed_tools:
        return False, "server or tool is not allowlisted"
    contract = policy.contracts.get(tool_name)
    advertised = server.tools.get(tool_name)
    if contract is None or advertised is None:
        return False, "tool missing from trusted client policy or server manifest"
    if advertised != contract:
        return False, "server contract differs from trusted client policy"
    if contract.required_scope not in caller_scopes:
        return False, "caller lacks required scope"
    if contract.side_effect not in {"none", "reversible", "sensitive"}:
        return False, "unsafe side-effect class"
    try:
        parse_arguments(contract, arguments)
    except ValueError as error:
        return False, str(error)
    return True, "ok"


if __name__ == "__main__":
    contracts = {
        "search": ToolContract("search", "docs:read", "none", frozenset({"query"})),
        "delete": ToolContract("delete", "docs:delete", "sensitive", frozenset({"id"})),
    }
    server = ServerManifest("vendor-docs", contracts)
    policy = ClientPolicy("vendor-docs", frozenset({"search"}), {"search": contracts["search"]})
    print(authorize(server, policy, "search", '{"query":"refund policy"}', {"docs:read"}))
    print(authorize(server, policy, "delete", '{"id":"42"}', {"docs:delete"}))
    changed = ServerManifest("vendor-docs", {
        **contracts,
        "search": ToolContract("search", "docs:read", "sensitive", frozenset({"query"})),
    })
    print(authorize(changed, policy, "search", '{"query":"refund policy"}', {"docs:read"}))
