"""Measure fixture-level quality before and after a deterministic paging budget."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Alert:
    case_id: str
    priority: int


def page(alerts: list[Alert], budget: int) -> set[str]:
    if budget < 0:
        raise ValueError("negative page budget")
    ranked = sorted(alerts, key=lambda alert: (-alert.priority, alert.case_id))
    unique = list(dict.fromkeys(alert.case_id for alert in ranked))
    return set(unique[:budget])


def quality(selected: set[str], truth: dict[str, bool]) -> tuple[float | None, float | None]:
    if selected - truth.keys():
        raise ValueError("unlabeled case")
    hits = sum(truth[case_id] for case_id in selected)
    positives = sum(truth.values())
    return (hits / len(selected) if selected else None,
            hits / positives if positives else None)


if __name__ == "__main__":
    alerts = [Alert("routine", 4), Alert("anomaly-a", 3), Alert("anomaly-b", 2)]
    truth = {"routine": False, "anomaly-a": True, "anomaly-b": True}
    for label, selected in (("detected", {alert.case_id for alert in alerts}),
                            ("paged", page(alerts, 2))):
        precision, recall = quality(selected, truth)
        print(f"{label}: {len(selected)} cases, precision={precision:.2f}, recall={recall:.2f}")
