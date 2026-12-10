"""Cross-check Python diagnostic cluster results against the pinned SDK adapter."""
import random
import sys
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
PYTHON_MATH_SOURCE = REPOSITORY_ROOT / "math" / "src"
if str(PYTHON_MATH_SOURCE) not in sys.path:
    sys.path.insert(0, str(PYTHON_MATH_SOURCE))

from violent_night.bonus_features import settle_bonus_connections, start_bonus_features
from violent_night.cascade import CascadeResult, CascadeStep
from violent_night.evaluator import Win, evaluate_grid
from violent_night.grid import Grid, Position
from violent_night.rules import DEFAULT_RULES, SymbolKind, payout_for
from game_config import GameConfig
from gamestate import GameState


class PythonSdkClusterParityTests(unittest.TestCase):
    class FakeSymbol:
        def __init__(self, name):
            self.name = name
            self.explode = False

        def check_attribute(self, key):
            return key == "wild" and self.name == "WILD"

    def test_full_sdk_paytable_matches_python_rule_tiers(self):
        config = GameConfig()
        for symbol_id, _tiers in DEFAULT_RULES.paytable:
            for cluster_size in range(DEFAULT_RULES.minimum_cluster, 50):
                self.assertAlmostEqual(
                    config.paytable[(cluster_size, symbol_id)],
                    payout_for(symbol_id, cluster_size, DEFAULT_RULES),
                    msg=f"{symbol_id} cluster size {cluster_size}",
                )

    def test_bonus_connection_order_and_multiplier_progression_match_python_engine(self):
        config = GameConfig()
        grid = Grid([["SCATTER"] * 7 for _ in range(7)])
        wins_first = (
            Win("K", tuple(Position(0, col) for col in range(5)), 5, 0.25),
            Win("A", tuple(Position(1, col) for col in range(5)), 5, 0.20),
        )
        wins_second = (
            Win("RAVEN", tuple(Position(2, col) for col in range(5)), 5, 0.60),
        )
        cascades = CascadeResult(
            initial_grid=grid,
            steps=(
                CascadeStep(1, wins_first, (), grid, 0.45, 0),
                CascadeStep(2, wins_second, (), grid, 0.60, 0),
            ),
            total_payout_x=1.05,
            final_grid=grid,
            stopped_by_limit=False,
            unique_scatter_count=0,
            retrigger_scatter_count=0,
        )

        for mode, expected_multipliers, expected_total, expected_next in (
            ("bonus_buy", [1, 2, 4], 3.10, 8),
            ("super_free_spins", [2, 4, 8], 6.20, 16),
        ):
            python_feature = start_bonus_features(mode)
            python_total, python_next = settle_bonus_connections(cascades, python_feature)

            state = GameState(config)
            state.betmode = mode
            state.reset_violent_night_feature_state()
            sdk_wins = []
            for step in cascades.steps:
                step_wins = [
                    {
                        "symbol": win.symbol_id,
                        "win": win.payout_x,
                        "positions": [
                            {"reel": position.column, "row": position.row}
                            for position in win.positions
                        ],
                        "meta": {
                            "winWithoutMult": win.payout_x,
                            "clusterMult": 1,
                        },
                    }
                    for win in step.wins
                ]
                state.settle_violent_night_connections(step_wins)
                sdk_wins.extend(step_wins)

            ordered_sdk_wins = sorted(
                sdk_wins, key=lambda win: win["meta"]["globalMult"]
            )
            self.assertEqual(
                [win["meta"]["globalMult"] for win in ordered_sdk_wins],
                expected_multipliers,
            )
            self.assertAlmostEqual(
                sum(win["win"] for win in ordered_sdk_wins),
                python_total,
            )
            self.assertAlmostEqual(python_total, expected_total)
            self.assertEqual(python_next.multiplier, expected_next)
            self.assertEqual(state.bonus_multiplier, python_next.multiplier)
            self.assertEqual(state.bonus_connection_count, python_next.connection_count)
            self.assertEqual(python_next.connection_count, 3)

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


    def test_seeded_random_boards_match_python_sdk_cluster_positions_and_payouts(self):
        rng = random.Random(20261210)
        config = GameConfig()
        state = GameState(config)
        symbols = ["A", "K", "Q", "J", "MASK", "RAVEN", "WILD", "SCATTER"]

        for board_index in range(250):
            sdk_board = [
                [self.FakeSymbol(rng.choices(symbols, weights=[10, 12, 14, 16, 18, 20, 3, 2])[0])
                 for _ in range(7)]
                for _ in range(7)
            ]
            python_grid = Grid([
                [sdk_board[reel][row].name for reel in range(7)]
                for row in range(7)
            ])
            state.board = sdk_board

            python_wins = evaluate_grid(python_grid, DEFAULT_RULES)
            sdk_clusters = state.get_clusters_with_ordered_single_use_wilds()

            expected = {}
            for win in python_wins:
                expected.setdefault(win.symbol_id, []).append(
                    frozenset((position.column, position.row) for position in win.positions)
                )
            actual = {}
            for symbol, clusters in sdk_clusters.items():
                for cluster in clusters:
                    if (len(cluster), symbol) in config.paytable:
                        actual.setdefault(symbol, []).append(frozenset(cluster))

            normalize = lambda values: {
                symbol: sorted(tuple(sorted(cluster)) for cluster in clusters)
                for symbol, clusters in values.items()
            }
            self.assertEqual(
                normalize(actual),
                normalize(expected),
                msg=f"SDK/Python cluster mismatch on seeded board {board_index}",
            )


if __name__ == "__main__":
    unittest.main()
