"""Compare fixed counterfactual observations for a two-factor incident."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Replay:
    model: str
    control: str
    reproduced: bool


def assess(rows: list[Replay]) -> str:
    cells = {(row.model, row.control): row.reproduced for row in rows}
    required = {(model, control) for model in ("baseline", "candidate")
                for control in ("healthy", "degraded")}
    if len(cells) != len(rows) or cells.keys() != required:
        raise ValueError("exactly one observation per matrix cell required")
    if not cells["candidate", "degraded"]:
        return "not-reproduced"
    if cells["baseline", "healthy"]:
        return "reference-also-fails"
    model_only = cells["candidate", "healthy"]
    control_only = cells["baseline", "degraded"]
    if model_only and control_only:
        return "both-individually-reproduce"
    if model_only:
        return "model-change-reproduces"
    if control_only:
        return "control-change-reproduces"
    return "joint-condition"


if __name__ == "__main__":
    for label, model_only, control_only in (
        ("incident matrix", False, False), ("control comparison", False, True),
    ):
        rows = [Replay("baseline", "healthy", False), Replay("candidate", "healthy", model_only),
                Replay("baseline", "degraded", control_only), Replay("candidate", "degraded", True)]
        print(f"{label}: {assess(rows)}")
