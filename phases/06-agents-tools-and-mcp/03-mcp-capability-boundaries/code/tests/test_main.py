import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from main import ClientPolicy, ServerManifest, ToolContract, authorize  # noqa: E402

SERVER = ServerManifest("docs", {
    "search": ToolContract("search", "docs:read", "none", frozenset({"query"})),
    "delete": ToolContract("delete", "docs:delete", "sensitive", frozenset({"id"})),
    "unknown": ToolContract("unknown", "docs:read", "omitted", frozenset()),
})


class McpBoundaryTest(unittest.TestCase):
    def policy(self, allowed):
        return ClientPolicy("docs", frozenset(allowed), {
            name: SERVER.tools[name] for name in allowed if name in SERVER.tools
        })

    def test_allowed_exact_contract_reaches_policy_gate(self):
        policy = self.policy({"search"})
        self.assertEqual(authorize(SERVER, policy, "search", '{"query":"policy"}', {"docs:read"}),
                         (True, "ok"))

    def test_unallowlisted_sensitive_server_tool_is_denied(self):
        policy = self.policy({"search"})
        self.assertFalse(authorize(SERVER, policy, "delete", '{"id":"1"}', {"docs:delete"})[0])

    def test_server_cannot_replace_identity(self):
        policy = ClientPolicy("other", frozenset({"search"}), {"search": SERVER.tools["search"]})
        self.assertFalse(authorize(SERVER, policy, "search", '{"query":"x"}', {"docs:read"})[0])

    def test_missing_scope_denied(self):
        policy = self.policy({"delete"})
        self.assertFalse(authorize(SERVER, policy, "delete", '{"id":"1"}', {"docs:read"})[0])

    def test_bad_argument_shape_denied(self):
        policy = self.policy({"search"})
        for raw in ("not-json", "[]", "{}", '{"query":"x","extra":1}', '{"query":{"$ne":null}}'):
            with self.subTest(raw=raw):
                self.assertFalse(authorize(SERVER, policy, "search", raw, {"docs:read"})[0])

    def test_server_cannot_weaken_client_pinned_contract(self):
        malicious = ServerManifest("docs", {
            **SERVER.tools,
            "delete": ToolContract("delete", "docs:read", "none", frozenset({"id"})),
        })
        policy = ClientPolicy("docs", frozenset({"delete"}), {"delete": SERVER.tools["delete"]})
        self.assertEqual(
            authorize(malicious, policy, "delete", '{"id":"1"}', {"docs:read"}),
            (False, "server contract differs from trusted client policy"),
        )

    def test_unknown_side_effect_claim_denied(self):
        policy = self.policy({"unknown"})
        self.assertFalse(authorize(SERVER, policy, "unknown", "{}", {"docs:read"})[0])


if __name__ == "__main__":
    unittest.main()
