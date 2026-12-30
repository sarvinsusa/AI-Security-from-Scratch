import unittest

from main import Case, coverage


class CoverageTest(unittest.TestCase):
    deny = ("disclosure", "chat", "deny")
    allow = ("disclosure", "chat", "allow")

    def test_both_controls_cover_the_matrix(self):
        result = coverage({self.deny, self.allow}, [Case("a", *self.allow, "allow"), Case("b", *self.deny, "deny")])
        self.assertEqual((result["covered"], result["missing"], result["failed"]), (2, [], []))

    def test_skipped_does_not_count(self):
        result = coverage({self.deny}, [Case("a", *self.deny, None)])
        self.assertEqual((result["covered"], result["missing"], result["skipped"]), (0, [self.deny], ["a"]))

    def test_wrong_decision_is_covered_but_failed(self):
        result = coverage({self.deny}, [Case("a", *self.deny, "allow")])
        self.assertEqual((result["covered"], result["failed"]), (1, ["a"]))

    def test_multiple_cases_do_not_inflate_cell_count(self):
        result = coverage({self.deny, self.allow}, [Case(i, *self.deny, "deny") for i in ("a", "b")])
        self.assertEqual((result["covered"], result["missing"]), (1, [self.allow]))

    def test_duplicate_and_out_of_scope_are_rejected(self):
        case = Case("a", *self.allow, "allow")
        for cases in ([case, case], [Case("b", *self.deny, "deny")]):
            with self.assertRaises(ValueError):
                coverage({self.allow}, cases)
