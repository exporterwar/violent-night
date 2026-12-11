import unittest
from dataclasses import replace

from violent_night.cascade import resolve_cascades, tumble
from violent_night.grid import Grid, Position
from violent_night.rules import DEFAULT_RULES


TEST_RULES = replace(DEFAULT_RULES, paytable=(("A", ((5, .20),)),))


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
            lambda: "SKULL",
        )
        self.assertEqual(result.rows, (
            ("SKULL", "SKULL"),
            ("Q", "K"),
            ("MASK", "J"),
        ))

    def test_resolves_one_cascade_then_stops(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        grid = Grid(rows)
        result = resolve_cascades(grid, lambda: "SCATTER", TEST_RULES)
        self.assertEqual(len(result.steps), 1)
        self.assertEqual(result.steps[0].payout_x, 0.20)
        self.assertEqual(result.total_payout_x, 0.20)
        self.assertFalse(result.stopped_by_limit)
        self.assertEqual(result.final_grid.rows[0][:5], ("SCATTER",) * 5)

    def test_unique_scatter_count_includes_initial_board_and_new_refills_once(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        draws = iter(["SCATTER", "A", "A", "A", "A"])
        result = resolve_cascades(Grid(rows), lambda: next(draws), TEST_RULES)
        self.assertEqual(result.unique_scatter_count, 45)
        self.assertEqual(result.steps[0].unique_scatter_count, 45)

    def test_per_column_refill_counts_new_scatters_once(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        grid = Grid(rows)
        calls = []

        def refill(column, count):
            calls.append((column, count))
            return ["SCATTER"] * count

        result = resolve_cascades(
            grid,
            rules=TEST_RULES,
            draw_symbols_for_column=refill,
        )
        self.assertEqual(result.unique_scatter_count, 49)
        self.assertTrue(calls)
        self.assertEqual(result.steps[0].unique_scatter_count, 49)

    def test_free_spin_retrigger_scatters_remain_on_board_through_processing(self):
        names = ("A", "K", "Q", "J", "MASK", "RAVEN")
        rows = [[names[(row + col) % len(names)] for col in range(7)] for row in range(7)]
        scatter_positions = ((0, 0), (3, 3), (6, 6))
        for row, col in scatter_positions:
            rows[row][col] = "SCATTER"
        initial = Grid(rows)
        draw_calls = []

        result = resolve_cascades(
            initial,
            lambda: draw_calls.append("draw") or "A",
            free_spin=True,
        )

        self.assertEqual(result.retrigger_scatter_count, 3)
        self.assertEqual(result.unique_scatter_count, 3)
        self.assertEqual(result.steps, ())
        self.assertEqual(result.final_grid.rows, initial.rows)
        self.assertEqual(draw_calls, [])
        for row, col in scatter_positions:
            self.assertEqual(result.final_grid[Position(row, col)], "SCATTER")

    def test_three_or_more_scatters_retrigger_without_moving(self):
        names = ("A", "K", "Q", "J", "MASK", "RAVEN")
        for count in (3, 5, 7, 49):
            with self.subTest(scatter_count=count):
                rows = [[names[(row + col) % len(names)] for col in range(7)] for row in range(7)]
                scatter_positions = [(i // 7, i % 7) for i in range(count)]
                for row, col in scatter_positions:
                    rows[row][col] = "SCATTER"
                initial = Grid(rows)
                result = resolve_cascades(initial, lambda: "A", free_spin=True)
                self.assertEqual(result.retrigger_scatter_count, count)
                self.assertEqual(result.unique_scatter_count, count)
                self.assertEqual(result.steps, ())
                self.assertEqual(result.final_grid.rows, initial.rows)

    def test_base_game_scatters_are_not_cleared_by_free_spin_retrigger_rule(self):
        names = ("A", "K", "Q", "J", "MASK", "RAVEN")
        rows = [[names[(row + col) % len(names)] for col in range(7)] for row in range(7)]
        for row, col in ((0, 0), (3, 3), (6, 6)):
            rows[row][col] = "SCATTER"
        initial = Grid(rows)
        result = resolve_cascades(initial, lambda: "A")
        self.assertEqual(result.retrigger_scatter_count, 0)
        self.assertEqual(result.unique_scatter_count, 3)
        self.assertEqual(result.steps, ())
        self.assertEqual(result.final_grid.rows, initial.rows)

    def test_no_win_means_no_refill_calls(self):
        grid = Grid([["SCATTER"] * 7 for _ in range(7)])
        calls = []
        result = resolve_cascades(grid, lambda: calls.append(1) or "A")
        self.assertEqual(result.steps, ())
        self.assertEqual(calls, [])

    def test_reports_limit_only_if_board_still_wins(self):
        limited = replace(TEST_RULES, cascade_limit=1)
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:5] = ["A"] * 5
        result = resolve_cascades(Grid(rows), lambda: "A", limited)
        self.assertTrue(result.stopped_by_limit)

    def test_round_cap_stops_before_refill_and_suppresses_retrigger(self):
        names = ("A", "K", "Q", "J", "MASK", "RAVEN")
        rows = [[names[(row + col) % len(names)] for col in range(7)] for row in range(7)]
        rows[0][:5] = ["A"] * 5
        for row, col in ((0, 6), (3, 3), (6, 6)):
            rows[row][col] = "SCATTER"
        initial = Grid(rows)
        draw_calls = []

        result = resolve_cascades(
            initial,
            lambda: draw_calls.append("draw") or "K",
            free_spin=True,
            payout_cap_x=0.01,
            rules=TEST_RULES,
        )

        self.assertTrue(result.stopped_by_cap)
        self.assertFalse(result.stopped_by_limit)
        self.assertEqual(result.retrigger_scatter_count, 0)
        self.assertEqual(result.unique_scatter_count, 3)
        self.assertEqual(result.final_grid.rows, initial.rows)
        self.assertEqual(draw_calls, [])


if __name__ == "__main__":
    unittest.main()
