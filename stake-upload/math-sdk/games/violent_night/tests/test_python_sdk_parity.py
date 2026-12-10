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
    BonusConnectionTracker, connection_order_key, settle_bonus_connections, start_bonus_features,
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
                            tuple(sorted(p.row * 7 + p.column for p in win.positions)),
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
        config.paytable = {(5, "A"): 0.20, (5, "K"): 0.20}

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
            # K is placed on the earlier row-major row; A has the later row.
            # Equal payouts make the approved position tie-break decisive.
            state.board[reel][0] = Symbol("K")
            state.board[reel][6] = Symbol("A")

        python_wins = (
            Win("K", tuple(Position(0, col) for col in range(5)), 5, 0.20),
            Win("A", tuple(Position(6, col) for col in range(5)), 5, 0.20),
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
        python_payouts = {"K": 0.20, "A": 0.05}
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
        state.observe_scatter_symbols()
        self.assertEqual(
            state.count_unique_scatter_symbols(),
            4,
            "Repeated scans of the same SDK Scatter objects must not double-count identities",
        )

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
        state.observe_scatter_symbols()
        self.assertEqual(
            state.count_unique_scatter_symbols(),
            python_result.unique_scatter_count,
            "A surviving Scatter object must remain counted exactly once after tumble",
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

    def test_sdk_multiplier_progression_stops_at_512x(self):
        state = GameState(GameConfig())
        state.betmode = "super_free_spins"
        state.reset_violent_night_feature_state()
        wins = [
            {
                "symbol": "A",
                "win": 0.20,
                "positions": [{"reel": index, "row": 0} for index in range(5)],
                "meta": {"winWithoutMult": 0.20, "clusterMult": 1},
            }
            for _ in range(12)
        ]
        with patch("game_executables.update_global_mult_event"):
            state.settle_violent_night_connections(wins)
        self.assertEqual(
            [win["meta"]["globalMult"] for win in wins],
            [2, 4, 8, 16, 32, 64, 128, 256, 512, 512, 512, 512],
        )
        self.assertEqual(state.bonus_multiplier, 512)
        self.assertEqual(state.bonus_connection_count, 12)

    def test_sdk_retrigger_handler_enforces_exactly_three_awards(self):
        state = GameState(GameConfig())
        state.tot_fs = 10
        state.bonus_spins_awarded = 10
        state.bonus_retriggers = 0
        state._seen_scatter_ids = {1, 2, 3, 4}
        with patch.object(state, "emit_scatter_feature_event") as emit:
            for expected_retriggers in (1, 2, 3):
                state.update_fs_retrigger_amt()
                self.assertEqual(state.bonus_retriggers, expected_retriggers)
                self.assertEqual(state.tot_fs, 10 + 5 * expected_retriggers)
            state.update_fs_retrigger_amt()
        self.assertEqual(state.bonus_retriggers, 3)
        self.assertEqual(state.bonus_spins_awarded, 25)
        self.assertEqual(state.tot_fs, 25)
        self.assertEqual(emit.call_count, 3)

    def test_equal_payout_connections_use_row_major_positions_not_symbol_id(self):
        state = GameState(GameConfig())
        state.betmode = "bonus_buy"
        state.reset_violent_night_feature_state()
        # K is intentionally supplied first and has a lexically later symbol ID.
        # Its row-major positions are earlier, so it must receive the first 1x.
        wins = [
            {
                "symbol": "A",
                "win": 0.20,
                "positions": [{"reel": index, "row": 1} for index in range(5)],
                "meta": {"winWithoutMult": 0.20, "clusterMult": 1},
            },
            {
                "symbol": "K",
                "win": 0.20,
                "positions": [{"reel": index, "row": 0} for index in range(5)],
                "meta": {"winWithoutMult": 0.20, "clusterMult": 1},
            },
        ]
        with patch("game_executables.update_global_mult_event"):
            state.settle_violent_night_connections(wins)
        by_symbol = {win["symbol"]: win for win in wins}
        self.assertEqual(by_symbol["K"]["meta"]["globalMult"], 1)
        self.assertEqual(by_symbol["A"]["meta"]["globalMult"], 2)
        self.assertEqual(state.bonus_multiplier, 4)

    def test_python_bonus_connection_key_uses_row_major_positions_not_symbol_id(self):
        # Equal base payouts: K has the earlier row-major cells despite its
        # lexically later symbol ID, so K must sort before A.
        k_win = Win("K", tuple(Position(0, col) for col in range(5)), 5, 0.20)
        a_win = Win("A", tuple(Position(1, col) for col in range(5)), 5, 0.20)
        self.assertLess(connection_order_key(k_win), connection_order_key(a_win))
        self.assertEqual(
            connection_order_key(k_win),
            (0.20, (0, 1, 2, 3, 4)),
        )

    def test_sdk_cluster_settlement_clips_last_connection_at_50000x_round_cap(self):
        state = GameState(GameConfig())
        state.betmode = "super_free_spins"
        state.gametype = state.config.freegame_type
        state.reset_violent_night_feature_state()
        state.bonus_multiplier = 512
        state.win_manager.running_bet_win = 49_999.9
        state.board = [
            [state.create_symbol("RAVEN") for _ in range(7)]
            for _ in range(7)
        ]

        state.get_clusters_update_wins()
        result = state.win_data
        self.assertEqual(len(result["wins"]), 1)
        self.assertAlmostEqual(result["totalWin"], 0.1, places=8)
        self.assertAlmostEqual(result["wins"][0]["win"], 0.1, places=8)
        self.assertAlmostEqual(
            result["wins"][0]["meta"]["winWithoutMult"]
            * result["wins"][0]["meta"]["globalMult"],
            0.1,
            places=8,
        )
        self.assertAlmostEqual(state.win_manager.running_bet_win, 50_000.0, places=8)
        state.emit_tumble_win_events()
        self.assertTrue(state.wincap_triggered)
        self.assertEqual(state.book.events[-1]["type"], "wincap")

    @staticmethod
    def _symbol_name(name):
        return {"W": "WILD", "S": "SCATTER"}.get(name, name)

    @classmethod
    def _grid_from_sdk_reveal(cls, event):
        reels = event["board"]
        padding = [cls._symbol_name(reel[0]["name"]) for reel in reels]
        rows = [
            [cls._symbol_name(reels[column][row + 1]["name"]) for column in range(7)]
            for row in range(7)
        ]
        return Grid(rows), padding

    @classmethod
    def _apply_sdk_tumble_event(cls, grid, padding, event):
        removed_by_reel = [set() for _ in range(7)]
        for position in event["explodingSymbols"]:
            removed_by_reel[position["reel"]].add(position["row"] - 1)

        next_columns = []
        next_padding = list(padding)
        for reel in range(7):
            removed_rows = removed_by_reel[reel]
            survivors = [
                grid.rows[row][reel]
                for row in range(7)
                if row not in removed_rows
            ]
            raw_new = event["newSymbols"][reel]
            if removed_rows:
                if not raw_new:
                    raise AssertionError(f"SDK omitted refill and padding symbols for reel {reel}")
                new_padding = cls._symbol_name(raw_new[0]["name"])
                # The old top-padding symbol enters the active grid on the
                # first removed cell; remaining newSymbols are active refills.
                active_refills = [
                    cls._symbol_name(symbol["name"])
                    for symbol in raw_new[1:]
                ] + [padding[reel]]
                next_padding[reel] = new_padding
            else:
                active_refills = []
            if len(active_refills) + len(survivors) != 7:
                raise AssertionError(
                    f"SDK tumble reconstruction produced {len(active_refills) + len(survivors)} "
                    f"symbols for reel {reel}, expected 7"
                )
            next_columns.append(active_refills + survivors)

        next_rows = [
            [next_columns[column][row] for column in range(7)]
            for row in range(7)
        ]
        return Grid(next_rows), next_padding

    def _assert_sdk_book_matches_python(self, state, mode_name):
        events = state.book.events
        current_grid = None
        padding = None
        current_game_type = None
        feature = None
        round_paid_x = 0.0
        spin_scatter_count = 0
        total_fs = 0
        retriggers = 0
        fs_updates = []
        observed_multiplier_events = []
        expected_multiplier_events = []
        observed_trigger_count = 0
        freegame_reveal_count = 0
        freegame_reveal_after_trigger = False

        for event_index, event in enumerate(events):
            self.assertEqual(
                event.get("index"),
                event_index,
                "SDK event indices must be contiguous and preserve book order",
            )
            event_type = event["type"]

            if event_type == "reveal":
                current_grid, padding = self._grid_from_sdk_reveal(event)
                current_game_type = event["gameType"]
                if current_game_type == state.config.freegame_type:
                    freegame_reveal_count += 1
                    freegame_reveal_after_trigger = observed_trigger_count == 1
                    self.assertTrue(
                        freegame_reveal_after_trigger,
                        "SDK entered Free Spins before emitting the feature trigger",
                    )
                spin_scatter_count = sum(
                    symbol == "SCATTER"
                    for row in current_grid.rows
                    for symbol in row
                )
                if current_game_type == state.config.freegame_type and feature is None:
                    feature_mode = {
                        "base": "natural_bonus",
                        "bonus_buy": "bonus_buy",
                        "super_free_spins": "super_free_spins",
                    }[mode_name]
                    feature = start_bonus_features(feature_mode)

            elif event_type == "tumbleBoard":
                if current_grid is None or padding is None:
                    self.fail("SDK emitted tumbleBoard before reveal")
                before_scatter_count = sum(
                    symbol == "SCATTER"
                    for row in current_grid.rows
                    for symbol in row
                )
                current_grid, padding = self._apply_sdk_tumble_event(
                    current_grid, padding, event
                )
                after_scatter_count = sum(
                    symbol == "SCATTER"
                    for row in current_grid.rows
                    for symbol in row
                )
                # Scatters never pay or explode, so the active-board count can
                # only increase when a previously unseen refill/padding
                # Scatter enters the visible grid.
                spin_scatter_count += max(0, after_scatter_count - before_scatter_count)

            elif event_type == "updateGlobalMult":
                observed_multiplier_events.append(event["globalMult"])

            elif event_type == "winInfo":
                if current_grid is None:
                    self.fail("SDK emitted winInfo before reveal")
                python_wins = evaluate_grid(current_grid, DEFAULT_RULES)
                ordered = sorted(
                    python_wins,
                    key=lambda win: (
                        win.payout_x,
                        tuple(sorted(p.row * 7 + p.column for p in win.positions)),
                    ),
                )
                expected = {}
                remaining_cap = max(0.0, state.config.wincap - round_paid_x)
                next_feature = feature
                for win in ordered:
                    multiplier = (
                        next_feature.multiplier
                        if current_game_type == state.config.freegame_type
                        else 1
                    )
                    raw_payout = win.payout_x * multiplier
                    clipped_payout = min(raw_payout, remaining_cap)
                    remaining_cap -= clipped_payout
                    key = (
                        win.symbol_id,
                        tuple(sorted((p.row, p.column) for p in win.positions)),
                    )
                    expected[key] = (
                        win.cluster_size,
                        int(round(clipped_payout * 100)),
                        multiplier,
                    )
                    if current_game_type == state.config.freegame_type:
                        expected_multiplier_events.append(multiplier)
                        next_feature = type(next_feature)(
                            multiplier=min(next_feature.multiplier * 2, 512),
                            connection_count=next_feature.connection_count + 1,
                            mode=next_feature.mode,
                        )

                actual = {}
                for win in event["wins"]:
                    key = (
                        win["symbol"],
                        tuple(sorted(
                            (position["row"] - 1, position["reel"])
                            for position in win["positions"]
                        )),
                    )
                    actual[key] = (
                        win["clusterSize"],
                        int(win["win"]),
                        int(win.get("meta", {}).get("globalMult", 1)),
                    )
                self.assertEqual(actual, expected, "SDK winInfo differs from Python evaluation")
                expected_total = sum(value[1] for value in expected.values())
                self.assertEqual(
                    int(event["totalWin"]),
                    expected_total,
                    "SDK board total differs from Python connection settlement",
                )
                round_paid_x += expected_total / 100.0
                if current_game_type == state.config.freegame_type and python_wins:
                    tracker = BonusConnectionTracker(
                        feature,
                        payout_cap_x=max(0.0, state.config.wincap - (round_paid_x - expected_total / 100.0)),
                    )
                    tracker.settle_step(tuple(python_wins))
                    feature = tracker.feature

            elif event_type == "freeSpinTrigger":
                observed_trigger_count += 1
                self.assertGreaterEqual(spin_scatter_count, 4)
                self.assertEqual(int(event["totalFs"]), 10)
                total_fs = int(event["totalFs"])

            elif event_type == "freeSpinRetrigger":
                retriggers += 1
                self.assertLessEqual(retriggers, 3)
                self.assertGreaterEqual(spin_scatter_count, 3)
                self.assertEqual(int(event["totalFs"]), total_fs + 5)
                total_fs = int(event["totalFs"])

            elif event_type == "updateFreeSpin":
                fs_updates.append((int(event["amount"]), int(event["total"])))
                self.assertEqual(int(event["total"]), total_fs)

            elif event_type == "finalWin":
                self.assertEqual(
                    int(event["amount"]),
                    int(round(state.book.payout_multiplier * 100)),
                )

        self.assertEqual(
            observed_multiplier_events,
            expected_multiplier_events,
            "SDK multiplier events differ from Python progression",
        )

        # The serialized event stream must close exactly once, with finalWin
        # last. Reconstruct the last visible 7x7 board from reveal/tumble
        # events and compare it with the SDK's terminal in-memory board.
        final_win_indices = [
            index for index, event in enumerate(events)
            if event["type"] == "finalWin"
        ]
        self.assertEqual(len(final_win_indices), 1)
        self.assertEqual(final_win_indices[0], len(events) - 1)
        self.assertIsNotNone(current_grid, "A paid SDK round must contain a reveal")
        terminal_sdk_grid = Grid([
            [
                self._symbol_name(state.board[column][row].name)
                for column in range(7)
            ]
            for row in range(7)
        ])
        self.assertEqual(
            current_grid.rows,
            terminal_sdk_grid.rows,
            "Replayed final visible board differs from the SDK terminal board",
        )

        freegame_end_indices = [
            index for index, event in enumerate(events)
            if event["type"] == "freeSpinEnd"
        ]
        if observed_trigger_count:
            self.assertEqual(len(freegame_end_indices), 1)
            self.assertLess(freegame_end_indices[0], final_win_indices[0])
            for index, event in enumerate(events):
                if event["type"] == "reveal" and event["gameType"] == state.config.freegame_type:
                    self.assertGreater(index, 0)
                    self.assertEqual(
                        events[index - 1]["type"],
                        "updateFreeSpin",
                        "Every Free Spin reveal must be preceded by its counter update",
                    )
        else:
            self.assertEqual(freegame_end_indices, [])

        wincap_indices = [
            index for index, event in enumerate(events)
            if event["type"] == "wincap"
        ]
        self.assertLessEqual(len(wincap_indices), 1)
        if wincap_indices:
            cap_index = wincap_indices[0]
            forbidden_after_cap = {
                "reveal", "tumbleBoard", "freeSpinTrigger",
                "freeSpinRetrigger", "updateFreeSpin",
            }
            self.assertFalse(
                any(event["type"] in forbidden_after_cap for event in events[cap_index + 1:]),
                "No further reveal, cascade, feature entry or FS may follow wincap",
            )
        self.assertAlmostEqual(
            round_paid_x,
            state.book.payout_multiplier,
            places=2,
            msg="Replayed SDK board payouts differ from final book payout",
        )
        if mode_name in {"bonus_buy", "super_free_spins"}:
            self.assertEqual(observed_trigger_count, 1)
        if observed_trigger_count:
            awarded_fs = 10 + 5 * retriggers
            self.assertEqual(total_fs, awarded_fs)
            self.assertEqual(
                len(fs_updates),
                awarded_fs,
                "Every awarded Free Spin must be consumed exactly once",
            )
            self.assertEqual(
                freegame_reveal_count,
                awarded_fs,
                "Every consumed Free Spin must have exactly one SDK freegame reveal",
            )
            self.assertTrue(freegame_reveal_after_trigger)
            self.assertEqual(fs_updates[0][0], 0)
            self.assertEqual(
                [amount for amount, _total in fs_updates],
                list(range(awarded_fs)),
                "SDK updateFreeSpin events must preserve the pinned SDK pre-increment counter semantics",
            )
            observed_totals = [total for _amount, total in fs_updates]
            self.assertEqual(
                observed_totals,
                sorted(observed_totals),
                "The SDK Free Spin total must never decrease after a retrigger",
            )
            self.assertEqual(observed_totals[-1], awarded_fs)
        else:
            self.assertEqual(retriggers, 0)
            self.assertEqual(freegame_reveal_count, 0)
            self.assertEqual(fs_updates, [])
        return observed_trigger_count

    def test_sdk_native_seeded_paid_rounds_replay_against_python_reference(self):
        config = GameConfig()
        # Search a bounded deterministic seed corpus until a genuine Base
        # outcome enters Natural Bonus; every attempted round is replayed.
        natural_bonus_rounds = 0
        for seed in range(1, 501):
            with self.subTest(mode="base", seed=seed):
                state = GameState(config)
                state.betmode = "base"
                state.criteria = "basegame"
                state.run_spin(seed, seed)
                natural_bonus_rounds += self._assert_sdk_book_matches_python(
                    state, "base"
                )
            if natural_bonus_rounds >= 5:
                break
        self.assertGreaterEqual(
            natural_bonus_rounds,
            5,
            "Fewer than five naturally generated Base rounds entered Natural Bonus in the 500-seed corpus",
        )

        # These are genuine SDK run_spin outcomes, not synthetic boards or a
        # replacement simulator; paid feature modes use the SDK-native FS lifecycle.
        # Expand the fixed seed corpus to cover more retrigger/cascade combinations.
        feature_seed_corpus = (
            ("bonus_buy", tuple(range(17, 117, 4))),
            ("super_free_spins", tuple(range(23, 123, 4))),
        )
        for mode_name, seeds in feature_seed_corpus:
            for seed in seeds:
                with self.subTest(mode=mode_name, seed=seed):
                    state = GameState(config)
                    state.betmode = mode_name
                    state.criteria = "freegame"
                    state.run_spin(seed, seed)
                    self._assert_sdk_book_matches_python(state, mode_name)


    def test_sdk_base_round_does_not_enter_bonus_after_wincap(self):
        state = GameState(GameConfig())
        state.wincap_triggered = False
        state.win_data = {"totalWin": 0}
        with (
            patch.object(state, "reset_seed"),
            patch.object(state, "reset_book"),
            patch.object(state, "draw_board"),
            patch.object(state, "get_clusters_update_wins", side_effect=lambda: setattr(
                state, "win_data", {"totalWin": 1}
            )),
            patch.object(state, "emit_tumble_win_events", side_effect=lambda: setattr(
                state, "wincap_triggered", True
            )),
            patch.object(state, "set_end_tumble_event"),
            patch.object(state.win_manager, "update_gametype_wins"),
            patch.object(state, "evaluate_finalwin"),
            patch.object(state, "check_repeat", side_effect=lambda: setattr(
                state, "repeat", False
            )),
            patch.object(state, "imprint_wins"),
            patch.object(state, "run_freespin_from_base") as start_bonus,
        ):
            state.run_spin(41, 41)

        self.assertTrue(state.wincap_triggered)
        start_bonus.assert_not_called()

    def test_sdk_freespin_round_stops_after_wincap_without_retrigger(self):
        state = GameState(GameConfig())
        state.fs = 0
        state.tot_fs = 10
        state.wincap_triggered = False
        state.win_data = {"totalWin": 0}
        with (
            patch.object(state, "reset_fs_spin"),
            patch.object(state, "update_freespin", side_effect=lambda: setattr(
                state, "fs", state.fs + 1
            )) as update_spin,
            patch.object(state, "draw_board") as reveal,
            patch.object(state, "get_clusters_update_wins", side_effect=lambda: setattr(
                state, "win_data", {"totalWin": 1}
            )),
            patch.object(state, "emit_tumble_win_events", side_effect=lambda: setattr(
                state, "wincap_triggered", True
            )),
            patch.object(state, "set_end_tumble_event"),
            patch.object(state.win_manager, "update_gametype_wins"),
            patch.object(state, "update_fs_retrigger_amt") as retrigger,
            patch.object(state, "end_freespin") as finish_bonus,
        ):
            state.run_freespin()

        update_spin.assert_called_once()
        reveal.assert_called_once()
        retrigger.assert_not_called()
        finish_bonus.assert_called_once()


    def test_sdk_check_repeat_does_not_reroll_after_max_win_cap(self):
        state = GameState(GameConfig())
        state.repeat = False
        state.repeat_count = 0
        state.wincap_triggered = True

        with (
            patch.object(state, "check_current_repeat_count") as repeat_guard,
            patch.object(state, "get_current_betmode_distributions") as distributions,
            patch.object(state, "get_current_distribution_conditions") as conditions,
        ):
            state.check_repeat()

        self.assertFalse(state.repeat)
        self.assertEqual(state.repeat_count, 1)
        repeat_guard.assert_called_once_with()
        distributions.assert_not_called()
        conditions.assert_not_called()


if __name__ == "__main__":
    unittest.main()
