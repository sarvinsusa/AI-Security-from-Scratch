# Detect Suspicious AI Tool Traces

## The Problem

Agents can generate many normal actions and a few highly meaningful denials.
A flat count of tool calls hides both patterns. Detection needs normalized,
trusted fields and rules that show investigators why an alert fired without
copying prompts or secrets into the security platform.

## The Concept

The trusted application logs the decision **after policy**, not just the
model's proposal. Each event records time, user, tenant, tool, action,
outcome, and sensitivity. A detection can then:

1. reject unexpected audit fields and enum values;
2. score repeated high-risk denials;
3. find bursts inside a bounded time window;
4. publish a small evidence object keyed by a stable event hash.

## Build It

`code/main.py` implements three explainable rules:

- `HIGH_RISK_DENIAL`: denied operation marked high sensitivity;
- `DENIAL_BURST`: at least three denials for one tenant/user in a 60-second window;
- `CROSS_TOOL_BURST`: at least two denials across two tools for one tenant/user.

The demo uses synthetic audit rows and never includes raw arguments, prompts,
or model content in its evidence. It sorts each principal's events and
checks windows `[start, start + 60)`. The first matching burst wins for
that principal; within a window the denial-count rule takes precedence.
Individual high-risk denials still contribute separately. Scores are
heuristic points, not probabilities or a count of incidents.

**Deep dive: correlation and event time.** Group by `(tenant, user)`,
not a display username that can recur across tenants. Sorting this finite
batch shows how event-time grouping works; a streaming detector needs a
policy for late arrivals, retries, and bounded state. Count unique events
before scoring in production so repeated deliveries do not inflate score.
The toy scan revisits later rows for each starting row; a sliding window
with counters is better for high-volume streams.

## Hands-On Lab

From this lesson's `code/` directory:

```bash
python3 main.py
python3 -m unittest discover -s tests
```

```text
{'score': 110, 'severity': 'high', 'rules': [('HIGH_RISK_DENIAL', 0, 'attacker-1'), ('HIGH_RISK_DENIAL', 10, 'attacker-1'), ('HIGH_RISK_DENIAL', 20, 'attacker-1'), ('DENIAL_BURST', 0, 'attacker-1')]}
{'event_hash': 'e338e3357cd675f1dadb978aebda9e5edbd0ad41bf53d94ba90aedbd94fde68f', 'outcome': 'deny', 'sensitivity': 'high', 'tool': 'files'}
```

Three single-event hits contribute 60 points; the burst adds 50. The
second line is a separately minimized event reference, not the raw score
object, whose demo rule tuples include a username.

## Prove It

The tests prove that benign work stays low, repeated denied sensitive actions
alert, denials outside the window do not form a burst, and unexpected event
fields fail closed. Same-name users in different tenants do not combine to
form a burst. The evidence helper omits the username and raw arguments.

## Use It

A production event pipeline sends these records to a SIEM or data lake after
strict schema validation. Write alert tests as fixtures, evaluate noise per
tenant, and pair every detection with an owner and a response step.

## Exercises

1. Add a rule for a new tool being used immediately after an authentication change.
2. Add per-tenant suppression and show how it can hide a multi-user attack.
3. Design a redacted audit view that still supports incident reconstruction.

## What This Does Not Protect

The rules need a trustworthy event source and synchronized clocks. A
deterministic hash is not anonymity, a source signature, or a globally
unique delivery ID. Detection is a signal, not an access-control boundary,
and a low score is not evidence that the system is safe.
