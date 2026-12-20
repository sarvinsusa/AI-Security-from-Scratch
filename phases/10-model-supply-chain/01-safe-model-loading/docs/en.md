# Safe Model Loading

## The Problem

Loading a model artifact can execute code before inference begins. Python
pickle represents object construction as instructions; `GLOBAL`,
`STACK_GLOBAL`, and `REDUCE` can resolve and call functions during
deserialization. A public model repository is a distribution channel, not a
trust guarantee. Hashing an unknown file only identifies its bytes; it does
not make those bytes safe.

## The Concept

Use layered controls in the right order:

1. Verify the artifact digest against a separately trusted pin.
2. Statically inspect the serialization format without deserializing it.
3. Reject unresolvable operations and imports outside a narrow reviewed
   allowlist.
4. Prefer non-executable formats and isolate any unavoidable conversion or
   legacy loading in a disposable, least-privilege environment.

The scanner uses `pickletools.genops`, which parses opcodes but does not run
the pickle. For `STACK_GLOBAL`, it accepts a module and name only when both
are statically visible as literal strings. Guessing from the last strings
on the stack can be bypassed by memo references. Static scanning still is
not a sandbox: scanner bugs, unsupported opcodes, and unsafe allowed
globals remain risks.

## Build It

`find_imports` walks pickle opcodes and collects explicit imports.
`scan` treats malformed streams and unresolved dynamic globals as unsafe.
`safe_load` checks SHA-256 first, scans the same bytes, and only then calls
`pickle.loads`. Its caller must obtain the pinned digest through a trusted
channel; calculating a digest from the downloaded file and trusting that
same value would prove nothing.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
good: (True, [])
evil: (False, ['posix.system'])
loaded: {'weights': [0.1, 0.2], 'bias': 0.0}
blocked: unsafe pickle imports: ['posix.system']
```

The malicious object is serialized but never loaded. The safe fixture is
loaded only after the digest and static policy checks pass.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests inspect every
supported protocol, catch a memo-indirection case, reject hash mismatches
before loading, and fail closed on truncated input. A safe scan does not
prove that a model's weights are benign.

## Use It

Prefer data-only formats such as Safetensors when supported; still verify
their parser, bounds, and tensor metadata. Pin a commit and file hashes, not
a mutable branch or tag. If legacy pickle is unavoidable, use a current,
restricted loader such as `weights_only=True` where applicable, audit the
allowlist, and isolate the process with no credentials, no network, and
read-only inputs. Record scanner and policy versions.

## Exercises

1. Add one narrowly scoped safe type and document why it cannot execute
   arbitrary constructors.
2. Build a memo-reference fixture that makes a global unresolved and ensure
   the scanner rejects it.
3. Compare the risk assumptions of pickle and a tensor-only format.

## What This Does Not Protect

The allowlist is not a proof of safety, and broadening it can enable gadget
chains. A valid artifact may contain poisoned or backdoored weights (Phase
07), leak private training data (Phase 09), or carry misleading metadata.
For untrusted artifacts, static checks do not replace isolation or
independent provenance.
