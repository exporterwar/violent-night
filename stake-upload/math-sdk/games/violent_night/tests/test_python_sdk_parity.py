"""Cross-check Python diagnostic cluster results against the pinned SDK adapter."""
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
PYTHON_MATH_SOURCE = REPOSITORY_ROOT / "math" / "src"
if str(PYTHON_MATH_SOURCE) not in sys.path:
    sys.path.insert(0, str(PYTHON_MATH_SOURCE))

from violent_night.evaluator import evaluate_grid
from violent_night.grid import Grid
from violent_night.rules import DEFAULT_RULES, SymbolKind
from game_config import GameConfig
from gamestate import GameState


class PythonSdkClusterParityTests(unittest.TestCase):
    class FakeSymbol:
        def __init__(self, name):
            self.name = name
            self.explode = False

        def check_attribute(self, key):
            return key == "wild" and self.name == "WILD"

    def test_wild_assignment_and_cluster_payouts_match_python_engine(self):
        config = GameConfig()
        state = GameState(config)

        # The Wild at reel 3 / row 3 touches both the A and K components.
        # A has priority in the owner-approved symbol order and claims it.
        sdk_board = [
            [self.FakeSymbol("SCATTER") for _ in range(7)]
            for _ in range(7)
        ]
        sdk_board[3][3] = self.FakeSymbol("WILD")
        for reel, row in ((2, 3), (1, 3), (0, 3), (2, 2), (2, 4)):
            sdk_board[reel][row] = self.FakeSymbol("A")
        for reel, row in ((4, 3), (5, 3), (6, 3), (4, 2), (4, 4)):
            sdk_board[reel][row] = self.FakeSymbol("K")

        state.board = sdk_board

        # Convert SDK reel-major [reel][row] layout to Python row-major grid.
        python_grid = Grid([
            [sdk_board[reel][row].name for reel in range(7)]
            for row in range(7)
        ])

        python_wins = evaluate_grid(python_grid, DEFAULT_RULES)
        sdk_clusters = state.get_clusters_with_ordered_single_use_wilds()

        python_order = [
            symbol.id for symbol in DEFAULT_RULES.symbols
            if symbol.kind is SymbolKind.PAY
        ]
        sdk_order = list(dict.fromkeys(symbol for _, symbol in config.paytable))
        self.assertEqual(sdk_order, python_order)

        python_by_symbol = {win.symbol_id: win for win in python_wins}
        python_positions_by_symbol = {
            win.symbol_id: {
                (position.column, position.row) for position in win.positions
            }
            for win in python_wins
        }
        sdk_by_symbol = {
            symbol: [
                {(reel, row) for reel, row in cluster}
                for cluster in clusters
                if (len(cluster), symbol) in config.paytable
            ]
            for symbol, clusters in sdk_clusters.items()
        }

        self.assertEqual(set(python_by_symbol), set(sdk_by_symbol))
        for symbol, python_win in python_by_symbol.items():
            self.assertEqual(len(sdk_by_symbol[symbol]), 1)
            self.assertEqual(sdk_by_symbol[symbol][0], python_positions_by_symbol[symbol])
            sdk_payout = config.paytable[(python_win.cluster_size, symbol)]
            self.assertAlmostEqual(sdk_payout, python_win.payout_x)

        self.assertIn("A", python_by_symbol)
        self.assertIn("K", python_by_symbol)
        self.assertEqual(python_by_symbol["A"].cluster_size, 6)
        self.assertEqual(python_by_symbol["K"].cluster_size, 5)
        self.assertIn((3, 3), python_positions_by_symbol["A"])
        self.assertNotIn((3, 3), python_positions_by_symbol["K"])


if __name__ == "__main__":
    unittest.main()
