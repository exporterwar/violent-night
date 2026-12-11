import random
import unittest

from violent_night.rng import ReelStripSampler, load_repository_reel_strips, make_symbol_drawer, validate_reel_strips
from violent_night.rules import DEFAULT_RULES


class ReelStripSamplerTests(unittest.TestCase):
    def test_legacy_repository_reels_are_rejected_for_v1(self):
        for reel_set in ("BR0", "FR0"):
            with self.subTest(reel_set=reel_set):
                with self.assertRaisesRegex(ValueError, "unknown symbols.*WILD"):
                    load_repository_reel_strips(reel_set)

    def test_candidate_reels_must_contain_all_eight_v1_symbols(self):
        incomplete = [("A", "K", "Q", "J", "MASK", "RAVEN", "SCATTER")] * 7
        with self.assertRaisesRegex(ValueError, "missing required V1 symbols.*SKULL"):
            validate_reel_strips(incomplete)

    def test_candidate_reels_reject_wild_even_if_all_v1_symbols_are_present(self):
        complete = [("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER", "WILD")] * 7
        with self.assertRaisesRegex(ValueError, "unknown symbols.*WILD"):
            validate_reel_strips(complete)

    def test_default_symbol_weights_are_unset_and_iid_sampler_fails_closed(self):
        self.assertTrue(all(symbol.weight is None for symbol in DEFAULT_RULES.symbols))
        with self.assertRaisesRegex(ValueError, "approved symbol weights are not configured"):
            make_symbol_drawer(random.Random(1))

    def test_draw_grid_uses_seven_consecutive_symbols_per_reel(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER", "A")
        sampler = ReelStripSampler(random.Random(123), [strip] * 7)
        grid = sampler.draw_grid()
        self.assertEqual((grid.height, grid.width), (7, 7))
        for column in range(7):
            start = sampler.reel_positions[column]
            expected = tuple(strip[(start + row) % len(strip)] for row in range(7))
            self.assertEqual(tuple(grid.rows[row][column] for row in range(7)), expected)

    def test_refill_matches_sdk_padding_and_reverse_prepend_order(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER", "A")
        sampler = ReelStripSampler(random.Random(1), [strip] * 7)
        sampler.reel_positions = [2] * 7
        sampler.top_symbols = ["K"] * 7

        self.assertEqual(sampler.refill_symbols_for_column(0, 2), ["A", "K"])
        self.assertEqual(sampler.reel_positions[0], 0)
        self.assertEqual(sampler.top_symbols[0], "A")

    def test_forced_feature_entry_board_has_exact_requested_scatter_count(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER")
        for requested in (4, 5, 6, 7):
            sampler = ReelStripSampler(random.Random(20261213), [strip] * 7)
            board = sampler.draw_forced_scatter_grid(requested)
            actual = sum(cell == "SCATTER" for row in board.rows for cell in row)
            self.assertEqual(actual, requested)

    def test_zero_refill_does_not_advance_reel(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER", "A")
        sampler = ReelStripSampler(random.Random(1), [strip] * 7)
        sampler.reel_positions = [2] * 7
        sampler.top_symbols = ["K"] * 7
        self.assertEqual(sampler.refill_symbols_for_column(0, 0), [])
        self.assertEqual(sampler.reel_positions[0], 2)
        self.assertEqual(sampler.top_symbols[0], "K")


if __name__ == "__main__":
    unittest.main()
