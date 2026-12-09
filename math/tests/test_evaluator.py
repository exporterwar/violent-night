import unittest

from violent_night.evaluator import evaluate_grid
from violent_night.grid import Grid


class EvaluatorTests(unittest.TestCase):
    def board(self, top):
        return Grid([top] + [["SCATTER"] * 7 for _ in range(6)])

    def test_pays_qualifying_connected_symbol_cluster(self):
        wins = evaluate_grid(self.board(["A", "A", "A", "A", "A", "SCATTER", "SCATTER"]))
        self.assertEqual(len(wins), 1)
        self.assertEqual((wins[0].symbol_id, wins[0].cluster_size, wins[0].payout_x), ("A", 5, .20))

    def test_wild_substitutes_for_pay_symbol(self):
        wins = evaluate_grid(self.board(["A", "A", "WILD", "A", "A", "SCATTER", "SCATTER"]))
        self.assertEqual([(w.symbol_id, w.cluster_size) for w in wins], [("A", 5)])

    def test_wild_position_is_not_reused_across_pay_symbols(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][:2] = ["A", "A"]
        rows[1][:2] = ["A", "A"]
        rows[0][2] = "WILD"
        rows[0][3:5] = ["K", "K"]
        rows[1][3:5] = ["K", "K"]
        wins = evaluate_grid(Grid(rows))
        uses = sum(sum(1 for p in win.positions if rows[p.row][p.column] == "WILD") for win in wins)
        self.assertLessEqual(uses, 1)

    def test_wild_only_does_not_pay(self):
        self.assertEqual(evaluate_grid(self.board(["WILD"] * 7)), ())

    def test_diagonal_cells_do_not_connect(self):
        rows = [["SCATTER"] * 7 for _ in range(7)]
        for i in range(5):
            rows[i][i] = "A"
        self.assertEqual(evaluate_grid(Grid(rows)), ())

    def test_scatter_does_not_pay(self):
        self.assertEqual(evaluate_grid(self.board(["SCATTER"] * 7)), ())

    def test_rejects_wrong_dimensions_and_unknown_symbols(self):
        with self.assertRaises(ValueError):
            evaluate_grid(Grid([["A"]]))
        rows = [["SCATTER"] * 7 for _ in range(7)]
        rows[0][0] = "NOT_A_SYMBOL"
        with self.assertRaises(ValueError):
            evaluate_grid(Grid(rows))


if __name__ == "__main__":
    unittest.main()
