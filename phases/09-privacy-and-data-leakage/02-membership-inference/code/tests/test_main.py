import unittest

from main import Result, evaluate


class MembershipTest(unittest.TestCase):
    def test_inclusive_threshold_and_confusion_counts(self):
        self.assertEqual(evaluate([.9, .8], [.8, .95, .96], .9), Result(1, 2, 1, 1))

    def test_equal_cohorts_give_no_advantage(self):
        self.assertEqual(evaluate([.9, .5], [.9, .5], .9).advantage, 0)

    def test_perfect_separation_gives_full_advantage(self):
        self.assertEqual(evaluate([.9], [.3], .9).advantage, 1)

    def test_unequal_cohort_sizes_do_not_share_denominator(self):
        result = evaluate([.9], [.95, .4, .5, .6], .9)
        self.assertEqual((result.tpr, result.fpr, result.advantage), (1, .25, .75))

    def test_invalid_scores_and_empty_cohort_are_rejected(self):
        for members, threshold in (([], .9), ([float("nan")], .9), ([.7], 1.2)):
            with self.subTest(members=members, threshold=threshold), self.assertRaises(ValueError):
                evaluate(members, [.6], threshold)
