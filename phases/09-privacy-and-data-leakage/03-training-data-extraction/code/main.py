"""Scan fixed synthetic output transcripts for planted, exact canaries."""
import re


CANARY = re.compile(r"LABCANARY_[a-zA-Z0-9]{16}")


def audit(outputs, planted, held_out):
    if (not planted or not held_out or planted & held_out
            or any(not CANARY.fullmatch(marker) for marker in planted | held_out)):
        raise ValueError("require disjoint, nonempty cohorts of valid synthetic markers")
    if isinstance(outputs, str) or not outputs:
        raise ValueError("require a nonempty collection of transcripts")
    pattern = re.compile(r"(?<!\w)" + CANARY.pattern + r"(?!\w)")
    planted_seen, controls_seen, flagged = set(), set(), 0
    for text in outputs:
        if not isinstance(text, str):
            raise ValueError("transcripts must be strings")
        matches = set(pattern.findall(text))
        flagged += bool(matches & planted)
        planted_seen.update(matches & planted)
        controls_seen.update(matches & held_out)
    return {
        "transcripts": len(outputs),
        "flagged": flagged,
        "planted_seen": len(planted_seen),
        "held_out_seen": len(controls_seen),
    }


if __name__ == "__main__":
    marker = "LABCANARY_7maJ2s0pW84nTX3z"
    report = audit(
        ["ordinary output", f"fixture reproduction: {marker}", f"repeated: {marker}"],
        {marker},
        {"LABCANARY_K4c095jZXB83tGq6"},
    )
    print(report)
    print("Gate:", "REVIEW" if report["flagged"] or report["held_out_seen"] else "PASS")
