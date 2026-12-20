# Model Hub Trust and Pinning

## The Problem

Model registries often present convenient names and branches such as
`latest` or `main`. Those references can move, and a mutable download may
mix configuration from one revision with weights from another. A model
card and download count are useful context, not cryptographic integrity
evidence.

## The Concept

Resolve a repository to an immutable commit identifier, then pin the
expected set of files and each file's digest. Verify both the snapshot
identity and the actual downloaded bytes. An exact file-set comparison
detects additions and omissions as well as altered content. Validate
paths before writing any snapshot to disk to prevent traversal outside
the chosen directory.

Trust has several independent dimensions: artifact identity, publisher,
build provenance, license, security of serialization, model behavior,
and suitability for the task. This lab verifies only repo/revision syntax,
file names, and hashes; it never contacts a hub.

## Build It

`verify_snapshot` requires an `owner/name`, a full 40-character lowercase
commit ID, matching expected and actual path sets, relative safe paths,
64-character SHA-256 pins, and byte-for-byte matches. A full commit ID is
more stable than a branch, but still needs to come from a trusted release
record.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
verified 2 pinned files from course/model-fixture@0123456789ab
mutable reference: revision must be a full immutable commit ID
```

The fixture uses synthetic config and tensor bytes. The abbreviated
revision is only for display; the verifier receives the entire commit ID.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests reject
mutable refs, file additions or omissions, digest mismatches, unsafe paths,
malformed hashes, and incomplete repository identities.

## Use It

Review publisher identity, model card, license, training provenance, and
serialization before downloading or loading. Resolve immutable revisions
and record expected file hashes from a separate trusted channel. Fetch in
a staging directory, verify before use, and load only through the controls
in lesson 01. Preserve the verified manifest with your AI-BOM and signed
release. Revalidate when registry content, dependencies, or trust policy
changes.

## Exercises

1. Add nested files and test normalized path collisions.
2. Build a policy that allows multiple approved repository owners but
   continues to require exact revision and file pins.
3. Distinguish a valid signature from a trustworthy model publisher.

## What This Does Not Protect

The synthetic pin does not prove the registry author is trusted, the
license is compatible, the weights are safe, or the model is free of
backdoors. Commit hashes establish immutable object identity, not the
honesty of the code or training process.
