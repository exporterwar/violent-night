import unittest
from dataclasses import replace

from violent_night.cascade import resolve_cascades, tumble
from violent_night.grid import Grid, Position
from violent_night.rules import DEFAULT_RULES


class CascadeTests(unittest.TestCase):
    def test_tumble_applies_gravity_and_refills_top(self):
        grid = Grid([
            ["A", "K"],
            ["Q", "J"],
            ["MASK", "RAVEN"],
        ])
        result = tumble(
            grid,
            {Position(0, 0), Position(2, 1)},
            lambda: "WILD",
        )
        self.assertEqual(result.rows, (
            ("WILD", "WILD"),
            ("Q", "K"),
            ("MASK", "J"),
        ))

    def test_resolves_one_cascade_then_stops(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        grid = Grid(rows)
        result = resolve_cascades(grid, lambda: "SCATTER")
        self.assertEqual(len(result.steps), 1)
        self.assertEqual(result.steps[0].payout_x, 0.20)
        self.assertEqual(result.total_payout_x, 0.20)
        self.assertFalse(result.stopped_by_limit)
        self.assertEqual(result.final_grid.rows[0][:5], ("SCATTER",) * 5)

    def test_unique_scatter_count_includes_initial_board_and_new_refills_once(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        draws = iter(["SCATTER", "A", "A", "A", "A"])
        result = resolve_cascades(Grid(rows), lambda: next(draws))
        self.assertEqual(result.unique_scatter_count, 45)
        self.assertEqual(result.steps[0].unique_scatter_count, 45)

    def test_no_win_means_no_refill_calls(self):
        grid = Grid([["SCATTER"] * 7 for _ in range(7)])
        calls = []
        result = resolve_cascades(grid, lambda: calls.append(1) or "A")
        self.assertEqual(result.steps, ())
        self.assertEqual(calls, [])

    def test_reports_limit_only_if_board_still_wins(self):
        limited = replace(DEFAULT_RULES, cascade_limit=1)
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        result = resolve_cascades(Grid(rows), lambda: "A", limited)
        self.assertTrue(result.stopped_by_limit)


if __name__ == "__main__":
    unittest.main()
