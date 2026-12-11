import unittest
from dataclasses import replace

from violent_night.evaluator import evaluate_grid
from violent_night.grid import Grid
from violent_night.rules import DEFAULT_RULES


TEST_RULES = replace(DEFAULT_RULES, paytable=(("A", ((5, .20),)),))


class EvaluatorTests(unittest.TestCase):
    def board(self, top):
        return Grid([top] + [["SCATTER"] * 7 for _ in range(6)])

    def test_finds_same_symbol_orthogonal_cluster_with_test_only_paytable(self):
        wins = evaluate_grid(
            self.board(["A", "A", "A", "A", "A", "SCATTER", "SCATTER"]),
            TEST_RULES,
        )
        self.assertEqual(len(wins), 1)
        self.assertEqual((wins[0].symbol_id, wins[0].cluster_size, wins[0].payout_x), ("A", 5, .20))

    def test_default_rules_fail_closed_on_any_winning_paying_cluster(self):
        with self.assertRaisesRegex(RuntimeError, "A has no owner-approved numeric paytable"):
            evaluate_grid(self.board(["A"] * 5 + ["SCATTER", "SCATTER"]))

    def test_no_cross_symbol_substitution(self):
        wins = evaluate_grid(self.board(["A", "A", "SKULL", "A", "A", "SCATTER", "SCATTER"]))
        self.assertEqual(wins, ())

    def test_skull_winning_cluster_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "SKULL has no owner-approved numeric paytable"):
            evaluate_grid(self.board(["SKULL"] * 5 + ["SCATTER", "SCATTER"]))

    def test_wild_is_not_a_registered_v1_symbol(self):
        with self.assertRaisesRegex(ValueError, "unknown symbols"):
            evaluate_grid(self.board(["A", "A", "WILD", "A", "A", "SCATTER", "SCATTER"]))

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
