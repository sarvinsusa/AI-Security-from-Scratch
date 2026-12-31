"""Triage fixed artifact lineage and evaluation evidence without loading models."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Evidence:
    artifact: str
    dataset: str
    provenance_verified: bool
    regression: bool | None


def triage(artifact: str, observations: list[Evidence], held_datasets: set[str]) -> str:
    current = [row for row in observations if row.artifact == artifact]
    if len(current) != 1 or not current[0].provenance_verified or not current[0].dataset:
        return "hold-unverified-lineage"
    row = current[0]
    if row.dataset in held_datasets:
        return "hold-linked-dataset"
    if row.regression is True:
        return "hold-regression"
    if row.regression is None:
        return "hold-missing-evaluation"
    return "no-indicator-in-scope"


if __name__ == "__main__":
    records = [Evidence("candidate", "dataset-held", True, False),
               Evidence("reference", "dataset-reviewed", True, False),
               Evidence("new", "dataset-reviewed", True, True)]
    for bundle in ("candidate", "reference", "new"):
        print(f"{bundle}: {triage(bundle, records, {'dataset-held'})}")
