import unittest
from dataclasses import replace

from main import Record, share


class PrivacyTest(unittest.TestCase):
    record = Record("INC-42", "blue", "reader", "blocked", "private prompt")

    def correlate(self, record):
        return share(record, record.incident, "responder", "correlate", b"fixture")

    def test_responder_only_gets_derived_fields(self):
        self.assertEqual(set(self.correlate(self.record)), {"outcome", "subject_ref"})
        self.assertEqual(self.correlate(self.record), self.correlate(replace(self.record, prompt="changed")))

    def test_scope_changes_do_not_preserve_subject_reference(self):
        token = self.correlate(self.record)["subject_ref"]
        for change in ({"incident": "INC-43"}, {"tenant": "green"}):
            self.assertNotEqual(token, self.correlate(replace(self.record, **change))["subject_ref"])

    def test_summary_cannot_join_individual_records(self):
        self.assertEqual(share(self.record, "INC-42", "reviewer", "summary", b""),
                         {"outcome": "blocked"})

    def test_purpose_and_incident_must_both_match(self):
        for incident, role, purpose in (("INC-43", "responder", "correlate"),
                                        ("INC-42", "reviewer", "correlate")):
            with self.assertRaises(PermissionError):
                share(self.record, incident, role, purpose, b"fixture")

    def test_outcome_cannot_echo_arbitrary_text(self):
        with self.assertRaises(ValueError):
            self.correlate(replace(self.record, outcome="private prompt"))
