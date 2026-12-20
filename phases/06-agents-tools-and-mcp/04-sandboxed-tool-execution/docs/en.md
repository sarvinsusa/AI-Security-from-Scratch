# Sandboxed Tool Execution

## The Problem

An allowed tool can still escape its intended boundary. A shell command
interpolates metacharacters, a path can traverse outside the workspace or
resolve through a symlink, and a child process can inherit API keys from the
host environment. A timeout alone does not restrict filesystem access,
network access, memory, or child processes.

## The Concept

Separate **planning** from **enforcement**. Before execution, build an
immutable plan containing:

- an argv tuple, never a shell command string;
- a resolved working directory contained by an approved root;
- an allowlisted program and bounded argument count/byte size;
- a positive timeout within policy;
- an explicit environment allowlist; and
- an explicit network policy.

The path check resolves `..` and symlinks before checking containment. The
environment is constructed from the supplied mapping rather than inherited
from the host. This reduces ambient authority, but a plan object is only a
description: the host must enforce it using an OS sandbox, container, or
similarly isolated runtime.

## Build It

`code/main.py` returns an `ExecutionPlan` and never starts a process. It
rejects unlisted executables, too many or oversized arguments, NUL bytes,
invalid timeouts, path escapes, and invalid environment entries. The
`network=False` field is declarative; it cannot disable network access by
itself.

The key distinction is between input validation and containment. A shell-free
argv prevents shell parsing, but an allowed program may have dangerous
semantics. A validated path can still refer to sensitive content if the
allowlist is too broad. OS-level controls must constrain the process even if
the plan builder contains a bug.

## Hands-On Lab

From the lesson directory:

```bash
python3 code/main.py
```

Observed output:

```text
argv: ('python3', '-c', "print('safe')")
working directory is inside root: True
timeout: 3s; environment entries: 0; network: False
```

This records a plan only; it does not execute Python or access the network.
The tests create a temporary workspace and symlink fixture to exercise
containment without touching files outside that fixture.

## Prove It

```bash
cd code && python3 -m unittest discover -s tests
```

Six tests verify a bounded shell-free plan, rejection of shells and
unallowlisted programs, path traversal and absolute escape rejection,
symlink escape rejection, timeout/argument limits, and exact environment
allowlisting.

## Use It

Pass the plan to a separate sandbox executor with a read-only root filesystem,
a per-run writable scratch directory, dropped privileges, process and
resource limits, bounded stdout/stderr, and network denial by default. Use
fresh credentials with only the required scope—or no credentials at all.
Destroy the scratch environment after the operation and retain only the
minimum evidence needed to diagnose it.

For path arguments, bind the requested file to an approved workspace object,
not merely a string that happens to resolve inside a directory. Defend
against time-of-check/time-of-use races by opening files relative to trusted
directory descriptors where supported and by constraining the executor's
filesystem view. Treat tool output as untrusted data.

## Exercises

1. Add file-argument rules that resolve only named workspace files and reject
   directories, symlink escapes, and special files.
2. Add CPU, memory, process-count, and output-byte limits to the execution
   contract.
3. Run a harmless allowlisted command inside a real local sandbox and compare
   the enforced controls with this plan's declarative fields.

## What This Does Not Protect

This plan builder is not an operating-system sandbox and does not execute
plans. It cannot revoke kernel privileges, block kernel exploits, isolate
users, or prevent an allowed program from misusing its own capabilities. The
`network` flag has no effect unless the executor enforces it. Production
systems need defense in depth: strict command selection plus independent
process isolation.
