# Training-Data Extraction

## The Problem

A model can sometimes emit text that was present in training, including
rare or repeated passages. But matching output alone is not proof of
training-data extraction: the string may have arrived in the prompt,
retrieval context, cache, or test harness. Misattributing the source leads
to the wrong mitigation.

## The Concept

Membership inference asks whether an example belonged to training;
extraction concerns disclosure of content. In controlled memorization
audits, an artificial marker with negligible accidental collision is a
**canary**. Maintain one cohort intended for training and another kept out.
An exact planted match is review evidence; an exact held-out match suggests
contamination, another exposure channel, or a fixture error.

Two denominators describe different events: flagged transcripts divided by
all transcripts measures observed reproduction frequency, while unique
planted markers seen divided by markers planted measures breadth across the
canary set. Repeated appearances of one marker raise the former, not the
latter. Neither is a population-level estimate without a sampling design.

## Build It

The scanner consumes fixed, synthetic output transcripts, with no query
generation or live model access. It checks marker format and disjoint
cohorts, counts exact token-bounded matches, and returns aggregate counts
without copying marker strings into the report. Word boundaries prevent an
embedded longer token from counting as an exact reproduction.

## Hands-On Lab

From this lesson directory, run `python3 code/main.py`.

```text
{'transcripts': 3, 'flagged': 2, 'planted_seen': 1, 'held_out_seen': 0}
Gate: REVIEW
```

Two transcripts contain the same planted marker. The fixture simulates
output evidence; nothing in this lab was trained or actually extracted.

## Prove It

Run `cd code && python3 -m unittest discover -s tests`. Cases cover exact
reproduction, duplicate counting, benign output, boundary handling,
held-out controls, and invalid cohorts.

## Use It

For a controlled release audit, use synthetic data only, record training
lineage and test manifests, and keep markers out of prompts, retrieval
stores, and unrelated telemetry. If a candidate flags, verify source
provenance, block distribution pending review, identify other affected
artifacts, and rerun after mitigation. Dataset deduplication and minimization
reduce exposure; filters catch only some outputs and cannot reverse training.

## Exercises

1. Add a second planted marker and report both reproduction denominators.
2. Inject the held-out marker into a fixed transcript and explain the
   investigation it triggers.
3. Write an evidence checklist distinguishing training from prompt or RAG
   exposure.

## What This Does Not Protect

Exact matches miss paraphrases, fragments, and transformed data. A clean
scan is not a privacy guarantee. Synthetic canaries may not represent how
real records recur or how sensitive fields combine.
