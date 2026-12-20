# Model Signing and Verification

## The Problem

A digest detects changed bytes only when the expected digest is trusted. If
an attacker can replace both model and digest, a checksum provides no
authenticity. Release systems need a verifiable binding between the artifact,
its identity, and an authorized release principal.

## The Concept

This lab authenticates a canonical statement containing artifact name,
version, and SHA-256 digest. It computes an HMAC-SHA256 over that statement
and a key identifier, then verifies with `hmac.compare_digest` before
checking the artifact bytes. Altering weights, version, name, or key ID
invalidates the tag.

HMAC is a **message authentication code**, not a public-key digital
signature. Every verifier holding the shared secret can also forge releases;
it offers neither signer separation nor non-repudiation. It demonstrates
the binding and verification workflow with only the Python standard
library. Production release systems should use reviewed asymmetric signing
and provenance formats such as Sigstore/cosign with DSSE or an organization
approved equivalent, backed by managed keys and signer identity policy.

## Build It

`canonical` serializes JSON with sorted keys and fixed separators, avoiding
multiple byte encodings of the same statement. `sign_artifact` hashes the
artifact and authenticates the canonical envelope. `verify_artifact`
rejects malformed schemas and unknown key IDs, verifies the tag, then
compares the computed digest. The key ID is a lookup hint, not proof of
identity by itself.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
verified: classifier
altered artifact: artifact digest mismatch
```

The artifact verifies using the local fixture key. Changed bytes retain
the old envelope and therefore fail the digest check after authentication.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover valid
verification, content and metadata tampering, unknown keys, and malformed
inputs. The test key is a public teaching fixture and must never be treated
as a secret.

## Use It

Sign a manifest that binds model digest, version, architecture or format,
and relevant provenance; protect private keys in an HSM or managed signing
service. Verifiers should obtain trusted public keys and signer policy
independently, check revocation and validity, and fail closed on unknown
identities. Define rotation, emergency revocation, transparency, and
reproducible build procedures. A valid signature authenticates the
signing authority's statement; it does not certify safety, license rights,
or model behavior.

## Exercises

1. Add a key rotation scenario with old and current key IDs.
2. Bind dataset and tokenizer digests into the signed release statement.
3. Explain why publishing an HMAC key to every consumer permits forgery.

## What This Does Not Protect

The shared key is embedded in a local exercise, has no protected storage or
rotation, and is not public-key signing. A signed compromised build remains
compromised. Verification also depends on correct key distribution,
revocation policy, canonicalization, and checking the exact bytes that are
later loaded.
