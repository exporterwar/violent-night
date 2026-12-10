"""Cross-check Python/SDK cluster, cascade, multiplier, cap and feature-event traces."""
import random
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
PYTHON_MATH_SOURCE = REPOSITORY_ROOT / "math" / "src"
if str(PYTHON_MATH_SOURCE) not in sys.path:
    sys.path.insert(0, str(PYTHON_MATH_SOURCE))

from violent_night.bonus import BonusState, apply_retrigger
from violent_night.bonus_features import (
    BonusConnectionTracker, settle_bonus_connections, start_bonus_features,
)
from violent_night.cascade import CascadeResult, CascadeStep, resolve_cascades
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


    def test_connection_multiplier_event_trace_matches_python_order(self):
        config = GameConfig()
        grid = Grid([["SCATTER"] * 7 for _ in range(7)])
        steps = (
            (
                Win("K", tuple(Position(0, col) for col in range(5)), 5, 0.30),
                Win("A", tuple(Position(1, col) for col in range(5)), 5, 0.20),
            ),
            (
                Win("RAVEN", tuple(Position(2, col) for col in range(5)), 5, 0.60),
            ),
        )

        for mode, starting_multiplier in (("bonus_buy", 1), ("super_free_spins", 2)):
            with self.subTest(mode=mode):
                state = GameState(config)
                state.betmode = mode
                state.reset_violent_night_feature_state()
                python_multiplier = starting_multiplier
                expected_event_trace = []
                sdk_event_trace = []

                for step_wins in steps:
                    ordered = sorted(
                        step_wins,
                        key=lambda win: (
                            win.payout_x,
                            win.symbol_id,
                            tuple(sorted((p.row, p.column) for p in win.positions)),
                        ),
                    )
                    for win in ordered:
                        expected_event_trace.append(python_multiplier)
                        python_multiplier = min(python_multiplier * 2, 512)

                    sdk_wins = [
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
                        for win in step_wins
                    ]
                    with patch(
                        "game_executables.update_global_mult_event",
                        side_effect=lambda current: sdk_event_trace.append(
                            current.global_multiplier
                        ),
                    ):
                        state.settle_violent_night_connections(sdk_wins)

                self.assertEqual(sdk_event_trace, expected_event_trace)
                self.assertEqual(state.bonus_multiplier, python_multiplier)
                self.assertEqual(state.bonus_connection_count, len(expected_event_trace))

    def test_simultaneous_connection_cap_allocation_matches_python_tracker(self):
        config = GameConfig()
        config.wincap = 0.25
        state = GameState(config)
        state.gametype = config.freegame_type
        state.global_multiplier = 1
        state.bonus_multiplier = 1
        state.bonus_connection_count = 0
        state.win_manager.running_bet_win = 0.0
        state.win_manager.tumble_win = 0.0
        config.paytable = {(5, "A"): 0.20, (5, "K"): 0.30}

        class Symbol:
            def __init__(self, name):
                self.name = name
                self.explode = False

            def check_attribute(self, key):
                return key == "wild" and self.name == "WILD"

        state.board = [
            [Symbol("SCATTER") for _ in range(7)]
            for _ in range(7)
        ]
        for reel in range(5):
            state.board[reel][0] = Symbol("A")
            state.board[reel][6] = Symbol("K")

        python_wins = (
            Win("A", tuple(Position(0, col) for col in range(5)), 5, 0.20),
            Win("K", tuple(Position(6, col) for col in range(5)), 5, 0.30),
        )
        tracker = BonusConnectionTracker(
            start_bonus_features("bonus_buy"),
            payout_cap_x=0.25,
        )
        python_step_payout, stopped = tracker.settle_step(python_wins)
        self.assertTrue(stopped)
        self.assertAlmostEqual(python_step_payout, 0.25)

        state.get_clusters_update_wins()
        sdk_payouts = {
            win["symbol"]: win["win"]
            for win in state.win_data["wins"]
        }
        python_payouts = {"A": 0.20, "K": 0.05}
        self.assertEqual(set(sdk_payouts), set(python_payouts))
        for symbol, expected in python_payouts.items():
            self.assertAlmostEqual(sdk_payouts[symbol], expected)
        self.assertAlmostEqual(state.win_data["totalWin"], python_step_payout)
        self.assertEqual(state.bonus_multiplier, tracker.feature.multiplier)
        self.assertEqual(state.bonus_connection_count, tracker.feature.connection_count)

    def test_real_sdk_tumble_board_and_scatter_trace_match_python_cascade(self):
        symbols = ("A", "K", "Q", "J", "MASK", "RAVEN")
        rows = [
            [symbols[(row + column) % len(symbols)] for column in range(7)]
            for row in range(7)
        ]
        rows[0][:5] = ["A"] * 5
        for column in range(4):
            rows[1][column] = "SCATTER"
        python_grid = Grid(rows)

        refill_by_column = {
            0: ["SCATTER"],
            1: ["J"],
            2: ["K"],
            3: ["A"],
            4: ["Q"],
        }

        def refill(column, count):
            return refill_by_column.get(column, [])[:count]

        python_result = resolve_cascades(
            python_grid,
            rules=DEFAULT_RULES,
            draw_symbols_for_column=refill,
        )
        self.assertEqual(len(python_result.steps), 1)
        self.assertEqual(python_result.unique_scatter_count, 5)

        config = GameConfig()
        state = GameState(config)
        state.betmode = "base"
        state.gametype = config.basegame_type
        state.global_multiplier = 1
        python_to_sdk_symbol = {"SCATTER": "S", "WILD": "W"}
        sdk_to_python_symbol = {"S": "SCATTER", "W": "WILD"}
        state.board = [
            [
                state.create_symbol(
                    python_to_sdk_symbol.get(python_grid.rows[row][reel], python_grid.rows[row][reel])
                )
                for row in range(7)
            ]
            for reel in range(7)
        ]
        state.reelstrip = [["Q", "J"] for _ in range(7)]
        state.reel_positions = [0] * 7
        state.top_symbols = [
            state.create_symbol(
                python_to_sdk_symbol.get(
                    refill_by_column[reel][0] if reel < 5 else "K",
                    refill_by_column[reel][0] if reel < 5 else "K",
                )
            )
            for reel in range(7)
        ]
        state.bottom_symbols = [state.create_symbol("Q") for _ in range(7)]
        state.reset_scatter_spin()
        state.observe_scatter_symbols()
        self.assertEqual(state.count_unique_scatter_symbols(), 4)

        # Let the pinned SDK discover and mark the actual winning cells, then
        # compare its win/tumble event payloads and execute its real tumble code.
        state.get_clusters_update_wins()
        self.assertEqual(len(state.win_data["wins"]), 1)
        self.assertEqual(state.win_data["wins"][0]["symbol"], "A")
        state.emit_tumble_win_events()
        state.tumble_game_board()

        win_event, tumble_update_event, tumble_event = state.book.events[-3:]
        self.assertEqual(win_event["type"], "winInfo")
        self.assertEqual(win_event["totalWin"], 20)
        self.assertEqual(win_event["wins"][0]["symbol"], "A")
        self.assertEqual(win_event["wins"][0]["win"], 20)
        self.assertEqual(
            win_event["wins"][0]["positions"],
            [{"reel": reel, "row": 1} for reel in range(5)],
        )
        self.assertEqual(tumble_update_event["type"], "updateTumbleWin")
        self.assertEqual(tumble_update_event["amount"], 20)
        self.assertEqual(tumble_event["type"], "tumbleBoard")
        self.assertEqual(
            tumble_event["explodingSymbols"],
            [{"reel": reel, "row": 1} for reel in range(5)],
        )
        self.assertEqual(
            tumble_event["newSymbols"],
            [[{"name": "Q"}] for _ in range(5)] + [[], []],
        )

        sdk_grid_after = Grid([
            [
                sdk_to_python_symbol.get(
                    state.board[reel][row].name,
                    state.board[reel][row].name,
                )
                for reel in range(7)
            ]
            for row in range(7)
        ])
        self.assertEqual(sdk_grid_after.rows, python_result.final_grid.rows)
        self.assertEqual(
            state.count_unique_scatter_symbols(),
            python_result.unique_scatter_count,
        )
        self.assertEqual(state.book.events[-1]["type"], "tumbleBoard")

    def test_retrigger_event_and_spin_state_match_python_bonus_state(self):
        python_bonus = BonusState(
            active=True,
            mode="natural_bonus",
            spins_remaining=3,
            spins_awarded_total=10,
            retriggers=1,
        )
        python_updated = apply_retrigger(python_bonus, 5)
        self.assertEqual(python_updated.spins_remaining, 8)
        self.assertEqual(python_updated.spins_awarded_total, 15)
        self.assertEqual(python_updated.retriggers, 2)

        state = GameState(GameConfig())
        state.tot_fs = 3
        state.bonus_spins_awarded = 10
        state.bonus_retriggers = 1
        state._seen_scatter_ids = {1, 2, 3, 4, 5}
        state.special_syms_on_board = {
            "scatter": [
                {"reel": index, "row": 1}
                for index in range(5)
            ]
        }
        with patch("game_executables.fs_trigger_event") as event:
            state.update_fs_retrigger_amt()

        self.assertEqual(state.tot_fs, python_updated.spins_remaining)
        self.assertEqual(state.bonus_spins_awarded, python_updated.spins_awarded_total)
        self.assertEqual(state.bonus_retriggers, python_updated.retriggers)
        event.assert_called_once_with(
            state,
            basegame_trigger=False,
            freegame_trigger=True,
        )



if __name__ == "__main__":
    unittest.main()
