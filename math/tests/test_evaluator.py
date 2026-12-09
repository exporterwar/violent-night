import unittest

from violent_night.evaluator import evaluate_grid
from violent_night.grid import Grid, Position


class EvaluatorTests(unittest.TestCase):
    def board(self, top):
        return Grid([top] + [["SCATTER"] * 7 for _ in range(6)])

    def test_pays_qualifying_connected_symbol_cluster(self):
        grid = self.board(["A", "A", "A", "A", "A", "SCATTER", "SCATTER"])
        wins = evaluate_grid(grid)
        self.assertEqual(len(wins), 1)
        self.assertEqual(wins[0].symbol_id, "A")
        self.assertEqual(wins[0].cluster_size, 5)
        self.assertEqual(wins[0].payout_x, 0.20)

    def test_wild_substitutes_for_pay_symbol(self):
        grid = self.board(["A", "A", "WILD", "A", "A", "SCATTER", "SCATTER"])
        wins = evaluate_grid(grid)
        self.assertEqual([(w.symbol_id, w.cluster_size) for w in wins], [("A", 5)])

    def test_wild_only_does_not_pay(self):
        grid = self.board(["WILD"] * 7)
        self.assertEqual(evaluate_grid(grid), ())

    def test_diagonal_cells_do_not_connect(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][0] = "A"
        rows[1][1] = "A"
        rows[2][2] = "A"
        rows[3][3] = "A"
        rows[4][4] = "A"
        self.assertEqual(evaluate_grid(Grid(rows)), ())

    def test_scatter_and_chaser_do_not_pay(self):
        grid = self.board(["SCATTER", "CHASER", "SCATTER", "CHASER",
                           "SCATTER", "CHASER", "SCATTER"])
        self.assertEqual(evaluate_grid(grid), ())

    def test_rejects_wrong_dimensions_and_unknown_symbols(self):
        with self.assertRaises(ValueError):
            evaluate_grid(Grid([["A"]]))
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][0] = "NOT_A_SYMBOL"
        with self.assertRaises(ValueError):
            evaluate_grid(Grid(rows))


if __name__ == "__main__":
    unittest.main()
