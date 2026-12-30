# Containers and Sandboxes for AI Workloads

## The Problem

An inference worker handles files from users and loads model artifacts. It
needs bounded scratch space and compute, not unrestricted access to the
machine. Running inside a container does not tell you what the process can
read, which kernel interfaces it can reach, or how much memory it can exhaust.

## The Concept

Namespaces change what resources a process sees; cgroups account for and
limit resource use. Neither is a substitute for limiting kernel capabilities
or system calls. A regular container usually shares the host kernel. For
higher-risk code, consider a sandboxed runtime or separate VM, and explicitly
review device access and the runtime's remaining shared components.

**Deep dive: separate authority, persistence, and availability.** Non-root
reduces ordinary process authority but does not neutralize privileged mode.
A read-only root filesystem controls the image filesystem, not a writable
mount. Budget scratch separately so one request cannot fill a shared volume;
configure CPU, process, and memory limits independently. A host mount can
expose files outside the image even if its own view is read-only. Keep model
artifacts on a narrowly scoped, immutable volume rather than mounting a host
directory. Keep credentials and the container runtime's control interface out
of worker reach. In Kubernetes, use the [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/)
as a starting point, not a full workload profile.

## Build It

`Worker` is a normalized configuration fixture. Check positive UID,
unprivileged mode, read-only root, no host mounts, and a memory limit
between 1 and 1024 MiB. The ceiling is an example for a small worker, not a
recommended model serving limit. Return all independent gaps so correcting
one setting does not hide another.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
baseline: profile satisfied
debug: non-root-required, privileged-mode
uncapped: host-mount, memory-limit
```

Debug and uncapped workers fail for different reasons. Removing a host
mount does not fix missing resource bounds.

## Prove It

Tests accept the exact memory ceiling, reject zero and an excessive limit,
and show that privilege, root identity, mount sources, and writability are
independent controls.

## Use It

At admission time inspect the effective specification after defaults and
mutations, including init and sidecar containers. At runtime verify the
actual UID, mounted volumes, seccomp profile, and enforced limits. Monitor
termination causes and keep rejected workloads out of production rather than
quietly relaxing the policy.

## Exercises

1. Add a separate allowlist for immutable artifact volumes.
2. Model a bounded scratch volume and distinguish it from a host mount.
3. Define evidence that a runtime enforced a memory bound.

## What This Does Not Protect

The lab never starts a process or validates capabilities, seccomp, user
namespaces, devices, or a runtime class. Passing the fixture does not
establish isolation or prove that a container can run untrusted code safely.
