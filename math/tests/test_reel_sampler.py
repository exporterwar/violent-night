import random
import unittest

from collections import Counter\n\nfrom violent_night.rng import ReelStripSampler, load_repository_reel_strips\nfrom violent_night.rules import DEFAULT_RULES


class ReelStripSamplerTests(unittest.TestCase):
    def test_canonical_br0_and_fr0_load_as_seven_valid_reels(self):
        known = {"A", "K", "Q", "J", "MASK", "RAVEN", "WILD", "SCATTER"}
        for reel_set in ("BR0", "FR0"):
            strips = load_repository_reel_strips(reel_set)
            self.assertEqual(len(strips), 7)
            self.assertTrue(all(len(strip) >= 7 for strip in strips))
            self.assertTrue({symbol for strip in strips for symbol in strip}.issubset(known))
            self.assertTrue(any("WILD" in strip for strip in strips))
            self.assertTrue(any("SCATTER" in strip for strip in strips))

    def test_reel_counts_match_the_shared_provisional_symbol_weights(self):
        expected = {symbol.id: symbol.weight for symbol in DEFAULT_RULES.symbols}
        for reel_set in ("BR0", "FR0"):
            for reel_number, strip in enumerate(load_repository_reel_strips(reel_set), start=1):
                self.assertEqual(dict(Counter(strip)), expected, f"{reel_set} reel {reel_number}")

    def test_reels_have_distributed_symbols_and_unstacked_scatters(self):
        for reel_set in ("BR0", "FR0"):
            for reel_number, strip in enumerate(load_repository_reel_strips(reel_set), start=1):
                max_run = 1
                run = 1
                for index in range(1, 2 * len(strip)):
                    if strip[index % len(strip)] == strip[(index - 1) % len(strip)]:
                        run += 1
                        max_run = max(max_run, run)
                    else:
                        run = 1
                self.assertLessEqual(max_run, 3, f"{reel_set} reel {reel_number} has a long symbol run")

                positions = [index for index, symbol in enumerate(strip) if symbol == "SCATTER"]
                self.assertEqual(len(positions), 2)
                distance = (positions[1] - positions[0]) % len(strip)
                circular_distance = min(distance, len(strip) - distance)
                self.assertGreaterEqual(
                    circular_distance, 7,
                    f"{reel_set} reel {reel_number} has stacked Scatters",
                )

    def test_draw_grid_uses_seven_consecutive_symbols_per_reel(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "WILD", "SCATTER", "A")
        sampler = ReelStripSampler(random.Random(123), [strip] * 7)
        grid = sampler.draw_grid()
        self.assertEqual((grid.height, grid.width), (7, 7))
        for column in range(7):
            start = sampler.reel_positions[column]
            expected = tuple(strip[(start + row) % len(strip)] for row in range(7))
            self.assertEqual(tuple(grid.rows[row][column] for row in range(7)), expected)

    def test_refill_matches_sdk_padding_and_reverse_prepend_order(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "WILD", "SCATTER", "A")
        sampler = ReelStripSampler(random.Random(1), [strip] * 7)
        sampler.reel_positions = [2] * 7
        sampler.top_symbols = ["K"] * 7

        self.assertEqual(sampler.refill_symbols_for_column(0, 2), ["A", "K"])
        self.assertEqual(sampler.reel_positions[0], 0)
        self.assertEqual(sampler.top_symbols[0], "A")

    def test_forced_feature_entry_board_has_exact_requested_scatter_count(self):
        sampler = ReelStripSampler.from_repository(random.Random(20261213), "BR0")
        for requested in (4, 5, 6, 7):
            board = sampler.draw_forced_scatter_grid(requested)
            actual = sum(cell == "SCATTER" for row in board.rows for cell in row)
            self.assertEqual(actual, requested)

    def test_zero_refill_does_not_advance_reel(self):
        strip = ("A", "K", "Q", "J", "MASK", "RAVEN", "WILD", "SCATTER", "A")
        sampler = ReelStripSampler(random.Random(1), [strip] * 7)
        sampler.reel_positions = [2] * 7
        sampler.top_symbols = ["K"] * 7
        self.assertEqual(sampler.refill_symbols_for_column(0, 0), [])
        self.assertEqual(sampler.reel_positions[0], 2)
        self.assertEqual(sampler.top_symbols[0], "K")


if __name__ == "__main__":
    unittest.main()
