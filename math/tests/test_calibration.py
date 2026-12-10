import random
import unittest
from collections import Counter

from violent_night.calibration import (
    build_candidate_reel_sets,
    validate_paying_weights,
)


class SymbolWeightCalibrationTests(unittest.TestCase):
    def setUp(self):
        self.uniform_weights = {
            "A": 15,
            "K": 15,
            "Q": 15,
            "J": 15,
            "MASK": 15,
            "RAVEN": 15,
        }

    def test_candidate_reels_keep_wild_scatter_fixed_and_pay_weights_exact(self):
        reel_sets = build_candidate_reel_sets(self.uniform_weights, seed=20261210)
        expected = Counter({
            **self.uniform_weights,
            "WILD": 3,
            "SCATTER": 2,
        })
        for reel_set in ("BR0", "FR0"):
            self.assertEqual(len(reel_sets[reel_set]), 7)
            for strip in reel_sets[reel_set]:
                self.assertEqual(len(strip), 95)
                self.assertEqual(Counter(strip), expected)

    def test_candidate_reels_are_deterministic_for_seed(self):
        first = build_candidate_reel_sets(self.uniform_weights, seed=42)
        second = build_candidate_reel_sets(self.uniform_weights, seed=42)
        self.assertEqual(first, second)

    def test_candidate_reels_use_distinct_br0_and_fr0_orders(self):
        reel_sets = build_candidate_reel_sets(self.uniform_weights, seed=42)
        self.assertNotEqual(reel_sets["BR0"], reel_sets["FR0"])

    def test_only_six_positive_paying_symbol_weights_are_accepted(self):
        with self.assertRaises(ValueError):
            validate_paying_weights({**self.uniform_weights, "WILD": 3})
        invalid = dict(self.uniform_weights)
        invalid["RAVEN"] = 0
        with self.assertRaises(ValueError):
            validate_paying_weights(invalid)

    def test_paying_weights_must_sum_to_ninety_with_locked_features(self):
        invalid = dict(self.uniform_weights)
        invalid["A"] = 14
        with self.assertRaises(ValueError):
            validate_paying_weights(invalid)


if __name__ == "__main__":
    unittest.main()
