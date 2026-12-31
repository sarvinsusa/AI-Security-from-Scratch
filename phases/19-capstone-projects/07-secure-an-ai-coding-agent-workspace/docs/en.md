# Secure an AI Coding Agent Workspace

## The Problem

A coding assistant should read documentation and edit source files in a
workspace. A friendly path label does not identify the file the executor
will actually open. Read permission also does not imply permission to edit
or execute.

## The Concept

Authorize the effective target inside a trusted filesystem boundary and
apply a separate allowlist for each action. Restrict the runtime as well
as the path policy. A request string and evidence about a resolved target
serve different purposes.

**Deep dive:** A string prefix is not a directory boundary. Compare
canonical path components, and bind the policy decision to the object opened
by the executor. Real filesystems add symlinks, mount boundaries, case
semantics, and races between resolution and use. Prefer OS-enforced
confinement with narrowly scoped read-only and writable mounts and a
separate execution policy. No directory string grants shell authority or
access to credentials.

## Build It

Take a virtual `Target` with a request label and trusted resolved parts.
Reject unsupported actions, malformed components, or destinations outside
the virtual workspace. Allow reads in `src`, `tests`, and `docs`, but
allow writes only in `src` and `tests`.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
write src/app.py: eligible
write docs/guide.md: scope-denied
read src/reference.txt: outside-workspace
```

The third request has a plausible label but fails at the effective target.

## Prove It

Tests cover a normal write, read/write separation, a foreign target,
malformed canonical components, and unsupported execution. Add a test
for an unapproved root component with a similar name.

## Use It

Submit a matrix mapping read, write, execution, and network to independent
enforcement points. Include allowed work and the default for unrecognized
actions. Relate the design to Phase 15 sandboxing and egress policy.

## Exercises

1. Separate test execution from file editing in the policy design.
2. Add an explicitly read-only virtual mount to the fixture.
3. Define an audit result that logs decisions without sensitive paths.

## What This Does Not Protect

The lab never resolves or opens a real path. It cannot prevent filesystem
races, execution, mount changes, or credential disclosure. Do not use it
as a filesystem sandbox.
