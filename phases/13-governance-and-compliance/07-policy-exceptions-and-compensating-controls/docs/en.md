# Policy Exceptions and Compensating Controls

## The Problem

A temporary waiver can quietly become permanent or expand to another
tenant or deployment. An exception that names a compensating control
but does not check whether it works can hide rather than reduce risk.

## The Concept

An **exception** is a narrowly scoped departure from a waivable internal
requirement. A **compensating control** reduces the exposure created by
that departure. It should cover the relevant threat and have verified
operation, not just a planned ticket. A manual review substitute, for
example, needs evidence that every scoped decision waits for review and
that the reviewers have time and authority to stop it.

An authorized approver must be independent of the owner. Bind the
decision to scope, requirement, owner, expiry, and control. Check expiry
at use time using an exclusive deadline. If the control fails, the
exception must stop applying even before that deadline. Exceptions cannot
waive external obligations or internally non-waivable requirements.

## Build It

`exception_status` matches the exact scope and requirement, checks
waivability, separation of duties and expiry, then requires current
verified evidence tied to the same scope, requirement, and control.
The caller supplies already-authenticated approvals and a trusted live
evidence set. The return value describes eligibility, not authorization
to perform an action by itself.

## Hands-On Lab

From the lesson directory run `python3 code/main.py`.

```text
tick 9: exception active
tick 10: exception expired
```

The same record and evidence do not qualify at the deadline. The normal
requirement applies again; there is no grace period in the fixture.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Tests cover exact
expiry, wrong scope, non-waivable requirements, missing live evidence,
self-approval, and malformed records.

## Use It

Record justification, residual risk, review cadence, evidence owner,
rollback deadline, and revocation conditions. Monitor the substitute
control and report exceptions approaching expiry. Require a new
decision for renewal; do not edit the old expiry in place. Retain
decision history and return to baseline enforcement on expiry or revoked
evidence.

## Exercises

1. Remove evidence before the deadline and verify eligibility ends.
2. Design an approval record binding the policy and release versions.
3. Specify an expiry action, a notification owner, and a rollback test.

## What This Does Not Protect

The lab does not authenticate identities, verify signatures, measure
control effectiveness, or sync clocks. It checks a trusted policy
decision at one instant; distributed enforcement requires consistency
and a revocation mechanism.
