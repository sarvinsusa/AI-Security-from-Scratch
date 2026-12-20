"""Verify a training provenance chain against its trusted recipe and data digest."""
import hashlib
import json
import re


STAGES = ("ingest", "transform", "train", "package")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def seal_stage(stage, input_digest, output_digest, config_digest, previous):
    body = {"stage": stage, "input": input_digest, "output": output_digest,
            "config": config_digest, "previous": previous}
    return {**body, "receipt": digest(canonical(body))}


def verify_chain(receipts, source_digest, approved_configs):
    if len(receipts) != len(STAGES):
        raise ValueError("pipeline must contain every stage exactly once")
    expected_input, previous = source_digest, ""
    for index, (receipt, stage) in enumerate(zip(receipts, STAGES)):
        if not isinstance(receipt, dict):
            raise ValueError(f"stage {index}: receipt must be an object")
        body = {key: receipt.get(key) for key in ("stage", "input", "output", "config", "previous")}
        if set(receipt) != {*body, "receipt"} or receipt["stage"] != stage:
            raise ValueError(f"stage {index}: unexpected receipt or order")
        if body["input"] != expected_input or body["previous"] != previous:
            raise ValueError(f"stage {stage}: broken input or receipt chain")
        if body["config"] != approved_configs.get(stage):
            raise ValueError(f"stage {stage}: unapproved configuration")
        if any(not isinstance(body[key], str) or not re.fullmatch(r"[0-9a-f]{64}", body[key])
               for key in ("input", "output", "config")):
            raise ValueError(f"stage {stage}: invalid digest")
        expected = digest(canonical(body))
        if not isinstance(receipt["receipt"], str) or receipt["receipt"] != expected:
            raise ValueError(f"stage {stage}: receipt mismatch")
        expected_input, previous = body["output"], receipt["receipt"]
    return expected_input


if __name__ == "__main__":
    source = digest(b"synthetic training snapshot")
    configs = {stage: digest(f"approved-{stage}-config".encode()) for stage in STAGES}
    receipts, current, previous = [], source, ""
    for stage in STAGES:
        output = digest(f"synthetic-{stage}-output".encode())
        receipt = seal_stage(stage, current, output, configs[stage], previous)
        receipts.append(receipt)
        current, previous = output, receipt["receipt"]
    print("pipeline result:", verify_chain(receipts, source, configs)[:12])
    changed = [*receipts[:-1], {**receipts[-1], "output": digest(b"unreviewed model")}]
    try:
        verify_chain(changed, source, configs)
    except ValueError as error:
        print("altered receipt:", error)
