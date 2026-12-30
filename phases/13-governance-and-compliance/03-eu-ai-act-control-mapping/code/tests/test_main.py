import unittest

from main import Mapping, review


class MappingTest(unittest.TestCase):
    def test_reviewed_applies_and_excluded_rows_can_close(self):
        rows = {"a": Mapping("applies", "scope", "e1"), "b": Mapping("excluded", "scope")}
        self.assertEqual(review({"a", "b"}, rows, {("a", "applies", "scope"), ("b", "excluded", "scope")},
                                {("a", "e1")}), {})

    def test_evidence_is_bound_to_the_topic(self):
        result = review({"a"}, {"a": Mapping("applies", "scope", "e1")},
                        {("a", "applies", "scope")}, {("b", "e1")})
        self.assertEqual(result, {"a": "missing accepted control evidence"})

    def test_unapproved_exclusion_stays_open(self):
        self.assertEqual(review({"a"}, {"a": Mapping("excluded", "scope")}, {("a", "applies", "scope")}, set()),
                         {"a": "needs applicability review"})

    def test_missing_and_unresolved_are_not_excluded(self):
        self.assertEqual(review({"a", "b"}, {"a": Mapping("unresolved", "draft")}, set(), set()),
                         {"a": "needs applicability review", "b": "missing applicability decision"})

    def test_unknown_applicability_status_fails(self):
        with self.assertRaises(ValueError):
            review({"a"}, {"a": Mapping("ignored", "scope")}, set(), set())
