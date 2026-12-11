import unittest
from collections import Counter

from violent_night.calibration import (
    V1_REEL_SYMBOLS,
    build_candidate_reel_sets,
    validate_symbol_counts,
)


# Test-only structural fixture. These values are not production weights or
# recommendations; the owner-approved SKULL/Scatter counts remain undecided.
TEST_COUNTS = {
    "A": 10,
    "K": 10,
    "Q": 10,
    "J": 10,
    "MASK": 10,
    "RAVEN": 10,
    "SKULL": 10,
    "S": 5,
}


class V1SymbolCalibrationStructureTests(unittest.TestCase):
    def test_inventory_is_exactly_seven_paying_symbols_and_scatter(self):
        self.assertEqual(
            V1_REEL_SYMBOLS,
            ("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "S"),
        )

    def test_explicit_eight_symbol_counts_are_preserved(self):
        counts = validate_symbol_counts(TEST_COUNTS, stops_per_reel=75)
        self.assertEqual(counts, TEST_COUNTS)

    def test_candidate_reels_have_seven_reels_and_exact_eight_symbol_counts(self):
        reel_sets = build_candidate_reel_sets(
            TEST_COUNTS,
            seed=20261211,
            stops_per_reel=75,
        )
        expected = Counter(TEST_COUNTS)
        for reel_set in ("BR0", "FR0"):
            self.assertEqual(len(reel_sets[reel_set]), 7)
            for strip in reel_sets[reel_set]:
                self.assertEqual(len(strip), 75)
                self.assertEqual(Counter(strip), expected)
                self.assertNotIn("W", strip)
                self.assertNotIn("WILD", strip)

    def test_candidate_reels_are_deterministic_for_seed(self):
        first = build_candidate_reel_sets(TEST_COUNTS, seed=42)
        second = build_candidate_reel_sets(TEST_COUNTS, seed=42)
        self.assertEqual(first, second)

    def test_candidate_reels_use_distinct_br0_and_fr0_orders(self):
        reel_sets = build_candidate_reel_sets(TEST_COUNTS, seed=42)
        self.assertNotEqual(reel_sets["BR0"], reel_sets["FR0"])

    def test_missing_skull_or_unknown_wild_is_rejected(self):
        missing_skull = dict(TEST_COUNTS)
        del missing_skull["SKULL"]
        with self.assertRaises(ValueError):
            validate_symbol_counts(missing_skull)

        legacy_wild = dict(TEST_COUNTS)
        del legacy_wild["SKULL"]
        legacy_wild["WILD"] = 10
        with self.assertRaises(ValueError):
            validate_symbol_counts(legacy_wild)

    def test_non_positive_counts_and_wrong_total_are_rejected(self):
        invalid = dict(TEST_COUNTS)
        invalid["SKULL"] = 0
        with self.assertRaises(ValueError):
            validate_symbol_counts(invalid)

        with self.assertRaises(ValueError):
            validate_symbol_counts(TEST_COUNTS, stops_per_reel=95)

    def test_optional_reel_order_constraints_are_enforced(self):
        with self.assertRaises(RuntimeError):
            build_candidate_reel_sets(
                TEST_COUNTS,
                seed=7,
                max_identical_run=1,
                max_attempts_per_reel=1,
            )


if __name__ == "__main__":
    unittest.main()
