"""Track evidence only after applicability has been independently reviewed."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Mapping:
    status: str
    decision_ref: str
    evidence_ref: str = ""


def review(required_topics, mappings, accepted_decisions, accepted_evidence):
    findings = {}
    for topic in sorted(required_topics):
        row = mappings.get(topic)
        if row is None:
            findings[topic] = "missing applicability decision"
        elif row.status not in ("applies", "excluded", "unresolved"):
            raise ValueError("unknown applicability status")
        elif row.status == "unresolved" or (topic, row.status, row.decision_ref) not in accepted_decisions:
            findings[topic] = "needs applicability review"
        elif row.status == "applies" and (topic, row.evidence_ref) not in accepted_evidence:
            findings[topic] = "missing accepted control evidence"
    return findings


if __name__ == "__main__":
    topics = {"Article 11", "Article 14"}
    rows = {"Article 11": Mapping("applies", "scope-1", "tech-file-r1"),
            "Article 14": Mapping("unresolved", "")}
    print("open findings:", review(topics, rows, {("Article 11", "applies", "scope-1")},
                                  {("Article 11", "tech-file-r1")}))
