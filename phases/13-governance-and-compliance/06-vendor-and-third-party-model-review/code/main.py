"""Review version-specific supplier evidence against explicit internal limits."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Offer:
    version: str
    region: str
    retention_days: int | None
    trains_on_inputs: bool | None
    incident_notice_hours: int | None


def findings(offer, approved_versions, approved_regions):
    issues = []
    if offer.version not in approved_versions:
        issues.append("model version not reviewed")
    if offer.region not in approved_regions:
        issues.append("processing region not approved")
    if type(offer.retention_days) is not int or not 0 <= offer.retention_days <= 7:
        issues.append("retention missing or outside limit")
    if offer.trains_on_inputs is not False:
        issues.append("input training not explicitly disabled")
    if type(offer.incident_notice_hours) is not int or not 1 <= offer.incident_notice_hours <= 24:
        issues.append("incident notice missing or outside limit")
    return issues


if __name__ == "__main__":
    approved = Offer("model-v1", "region-a", 7, False, 24)
    updated = replace(approved, version="model-v2", trains_on_inputs=None)
    print("reviewed offer:", findings(approved, {"model-v1"}, {"region-a"}))
    print("updated offer:", findings(updated, {"model-v1"}, {"region-a"}))
