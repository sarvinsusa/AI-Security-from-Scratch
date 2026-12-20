# Tool Call Firewall

## The Problem

An agent's tool call is model output. The model may have read attacker-controlled
documents, emails, web pages, or tool results, so an attacker can influence the
proposal indirectly. If application code executes every proposed operation,
the model becomes a confused deputy: untrusted text can steer a process that
has real user credentials and capabilities.

The security boundary is not the model's refusal behavior or its hidden system
prompt. It is the application code immediately before dispatch. Model output
is a **request**, never an authorization decision.

## The Concept

Keep the identities and authority inputs separate:

- The model proposes a tool name, action, and resource.
- The authentication layer supplies the current user.
- Server policy supplies the tool registry and the user's permissions.
- A trusted approval workflow supplies approval for sensitive actions.
- The firewall decides whether the exact proposal may reach a tool.

The lab's gate checks the tool allowlist, known action set, user permission,
and approval flag in that order. Unknown or malformed proposals fail closed.
The model's extra `approved` field is not read by `parse_model_output`; only
the application argument to `execute(..., approved=...)` can represent a
trusted UI decision. A denied call raises before tool invocation.

This distinction is a capability boundary: a model can select among
operations exposed to it, but it cannot enlarge the server-owned set of
operations or the user's permission set.

## Build It

`code/main.py` uses small `User` and `ToolCall` records and a registry mapping
tool names to functions. `parse_model_output` turns JSON into a proposal;
`authorize` evaluates policy; `execute` records the decision and dispatches
only after authorization. The demo tool has no external side effects.

The toy policy grants `files:read` to Alice. It does not have resource-level
ownership rules, so it models a tool/action grant rather than a complete
production authorization policy. Extra model fields are ignored rather than
used as authority; production schemas should additionally impose exact field
sets, types, lengths, and resource constraints.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
ALLOW read notes.txt: done
DENY  alice lacks files:delete
DENY  unknown tool 'shell'
DENY  malformed tool call
4 decisions audited
```

The four proposals exercise an allowed read, a sensitive action without
permission, an unregistered tool, and malformed text. Compare the second
proposal's model-supplied `approved: true` field with the actual denial: the
field never becomes application approval.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests cover an allowed read, unauthorized writes even when the caller
passes an approval flag, missing approval, model self-approval, unknown or
malformed calls, and auditing of decisions. The tests use a fake tool function
so denied calls cannot affect a real resource.

## Use It

Apply the same pattern to MCP clients, agent SDKs, workflow engines, and cloud
agent platforms:

1. Authenticate the user outside the model.
2. Resolve a narrow tool registry and resource policy for that identity.
3. Validate a structured proposal against a server-owned contract.
4. Require a separate approval receipt for high-impact calls.
5. Dispatch only the validated call and record a bounded result.

Re-authorize at the resource boundary even if a UI or model-facing layer
already checked policy. Use per-user, short-lived credentials instead of a
shared all-powerful tool token. Treat tool results as untrusted input on the
next model turn.

## Exercises

1. Reject unknown JSON fields and non-string tool/action/resource values; test
   nulls, numbers, duplicate keys, and oversized resource names.
2. Add an owner check so Alice can read only resources belonging to her.
3. Prove with a call counter that every denied proposal is rejected before
   the tool function runs.

## What This Does Not Protect

An allowed read may still expose data in a later model reply. A user can have
legitimate permission to do something harmful, and a human can approve a
request without understanding it. This toy has no resource-level policy,
rate limits, tool sandbox, or output data-loss controls. Lesson 02 binds
approval to exact call contents; lesson 04 constrains process execution.
