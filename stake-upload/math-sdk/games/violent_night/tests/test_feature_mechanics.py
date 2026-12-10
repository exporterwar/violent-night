"""SDK adapter tests for approved multiplier progression and Scatter-preserving retriggers."""
import csv
import unittest
from pathlib import Path
from unittest.mock import patch

from game_config import GameConfig
from gamestate import GameState


class FeatureMechanicsTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(GameConfig())
        self.state.book = type("FakeBook", (), {"events": [], "add_event": lambda s, e: s.events.append(e)})()
        self.state.betmode = "base"
        self.state.tot_fs = 10
        self.state.reset_violent_night_feature_state()
        self.state.bonus_spins_awarded = 10

    @staticmethod
    def wins():
        # Deliberately supplied in reverse payout order to verify stable low-to-high settlement.
        return [
            {"symbol": "K", "win": 8.0, "positions": [{"reel": 1, "row": 1}],
             "meta": {"winWithoutMult": 4.0, "clusterMult": 1, "globalMult": 1}},
            {"symbol": "A", "win": 2.0, "positions": [{"reel": 0, "row": 0}],
             "meta": {"winWithoutMult": 2.0, "clusterMult": 1, "globalMult": 1}},
        ]

    def test_natural_and_regular_bonus_first_connection_pays_one_x(self):
        for mode in ("base", "bonus_buy"):
            with self.subTest(mode=mode):
                self.state.betmode = mode
                self.state.reset_violent_night_feature_state()
                wins = self.wins()
                self.state.settle_violent_night_connections(wins)
                # Input order is K then A; settlement sorts A first at 1x,
                # then K pays at 2x. The caller's wins-list order is preserved.
                self.assertEqual([w["win"] for w in wins], [8.0, 2.0])
                self.assertEqual([w["meta"]["globalMult"] for w in wins], [2, 1])
                self.assertEqual(self.state.bonus_multiplier, 4)

    def test_equal_payout_tie_uses_canonical_row_major_position_order(self):
        # SDK coordinates are reel/row. Row-major grid order is row then column.
        later_cell = {
            "symbol": "A", "win": 2.0, "positions": [{"reel": 0, "row": 1}],
            "meta": {"winWithoutMult": 2.0, "clusterMult": 1, "globalMult": 1},
        }
        earlier_cell = {
            "symbol": "A", "win": 2.0, "positions": [{"reel": 1, "row": 0}],
            "meta": {"winWithoutMult": 2.0, "clusterMult": 1, "globalMult": 1},
        }
        wins = [later_cell, earlier_cell]
        self.state.settle_violent_night_connections(wins)
        self.assertEqual(earlier_cell["meta"]["globalMult"], 1)
        self.assertEqual(later_cell["meta"]["globalMult"], 2)

    def test_single_first_connection_pays_one_x_and_continues_cascade(self):
        self.state.betmode = "base"
        self.state.reset_violent_night_feature_state()
        wins = [{"symbol": "A", "win": 2.0, "positions": [{"reel": 0, "row": 0}],
                 "meta": {"winWithoutMult": 2.0, "clusterMult": 1, "globalMult": 1}}]
        self.state.settle_violent_night_connections(wins)
        self.assertEqual(wins[0]["win"], 2.0)
        self.assertEqual(wins[0]["meta"]["globalMult"], 1)
        self.state.win_data = {"totalWin": 2.0, "wins": wins}
        self.state.wincap_triggered = False
        self.assertTrue(self.state.should_continue_cascades())
        self.state.win_data["totalWin"] = 0.0
        self.assertFalse(self.state.should_continue_cascades())

    def test_super_free_spins_first_connection_pays_two_x(self):
        self.state.betmode = "super_free_spins"
        self.state.reset_violent_night_feature_state()
        wins = self.wins()
        self.state.settle_violent_night_connections(wins)
        self.assertEqual([w["meta"]["globalMult"] for w in wins], [4, 2])
        self.assertEqual([w["win"] for w in wins], [16.0, 4.0])
        self.assertEqual(self.state.bonus_multiplier, 8)

    def test_multiplier_progression_carries_through_real_sdk_free_spin_reset(self):
        # Exercise the pinned SDK reset implementation, not a mocked parent.
        for mode in ("base", "bonus_buy", "super_free_spins"):
            with self.subTest(mode=mode):
                self.state.betmode = mode
                self.state.tot_fs = 10
                self.state.bonus_multiplier = 8
                self.state.bonus_connection_count = 3
                self.state._seen_scatter_ids = {1, 2, 3, 4}
                self.state._seen_scatter_objects = {1: object()}
                self.state._scatter_positions_seen = [{"reel": 0, "row": 0}]
                self.state.reset_fs_spin()
                self.assertEqual(self.state.bonus_multiplier, 8)
                self.assertEqual(self.state.bonus_connection_count, 3)
                self.assertEqual(self.state.bonus_spins_awarded, self.state.tot_fs)
                self.assertEqual(self.state.count_unique_scatter_symbols(), 0)
                self.assertEqual(self.state.fs, 0)
                self.assertEqual(self.state.gametype, self.state.config.freegame_type)

    def test_wild_is_assigned_once_in_configured_symbol_order(self):
        class FakeSymbol:
            def __init__(self, name, wild=False):
                self.name = name
                self.wild = wild
                self.explode = False
            def check_attribute(self, key):
                return key == "wild" and self.wild

        self.state.board = [
            [FakeSymbol(f"X{r}-{c}") for c in range(7)]
            for r in range(7)
        ]
        self.state.board[3][3] = FakeSymbol("W", wild=True)
        for r, c in ((2, 3), (1, 3), (0, 3), (2, 2), (2, 4)):
            self.state.board[r][c] = FakeSymbol("A")
        for r, c in ((4, 3), (5, 3), (6, 3), (4, 2), (4, 4)):
            self.state.board[r][c] = FakeSymbol("K")

        clusters = self.state.get_clusters_with_ordered_single_use_wilds()
        self.assertEqual(len(clusters["A"][0]), 6)
        self.assertEqual(len(clusters["K"][0]), 5)
        self.assertIn((3, 3), clusters["A"][0])
        self.assertNotIn((3, 3), clusters["K"][0])

    def test_overall_win_cap_clips_simultaneous_cluster_payout(self):
        self.state.config.wincap = 10.0
        self.state.win_manager.running_bet_win = 8.0
        self.state.board = []
        self.state.gametype = self.state.config.basegame_type
        self.state.global_multiplier = 1
        self.state.config.paytable = {(5, "A"): 5.0, (5, "K"): 8.0}
        self.state.win_manager.update_spinwin = lambda amount: None
        self.state.win_manager.tumble_win = 0
        self.state.get_clusters_with_ordered_single_use_wilds = lambda: {
            "A": [[(0, 0)] * 5],
            "K": [[(0, 1)] * 5],
        }

        class FakeSymbol:
            explode = False
            def check_attribute(self, key):
                return False

        self.state.board = [[FakeSymbol(), FakeSymbol()]]
        with patch("game_calculations.Cluster.evaluate_clusters") as evaluate:
            evaluate.return_value = (
                self.state.board,
                {"totalWin": 13.0, "wins": [
                    {"symbol": "A", "clusterSize": 5, "win": 5.0, "positions": [], "meta": {"winWithoutMult": 2.5, "clusterMult": 2, "globalMult": 1}},
                    {"symbol": "K", "clusterSize": 5, "win": 8.0, "positions": [], "meta": {"winWithoutMult": 8.0, "clusterMult": 1, "globalMult": 1}},
                ]},
                13.0,
            )
            self.state.get_clusters_update_wins()
        self.assertEqual(self.state.win_data["totalWin"], 2.0)
        self.assertEqual(sum(w["win"] for w in self.state.win_data["wins"]), 2.0)
        # The pinned Web SDK displays winWithoutMult * globalMult.
        self.assertEqual(
            sum(w["meta"]["winWithoutMult"] * w["meta"]["globalMult"] for w in self.state.win_data["wins"]),
            2.0,
        )

    def test_win_info_display_includes_cluster_multiplier_in_base_game(self):
        self.state.config.wincap = 1000.0
        self.state.win_manager.running_bet_win = 0.0
        self.state.board = []
        self.state.gametype = self.state.config.basegame_type
        self.state.global_multiplier = 1
        self.state.config.paytable = {(5, "A"): 5.0}
        self.state.win_manager.update_spinwin = lambda amount: None
        self.state.win_manager.tumble_win = 0
        self.state.get_clusters_with_ordered_single_use_wilds = lambda: {"A": [[(0, 0)] * 5]}

        class FakeSymbol:
            explode = False
            def check_attribute(self, key):
                return False

        self.state.board = [[FakeSymbol()]]
        with patch("game_calculations.Cluster.evaluate_clusters") as evaluate:
            evaluate.return_value = (
                self.state.board,
                {"totalWin": 10.0, "wins": [
                    {"symbol": "A", "clusterSize": 5, "win": 10.0, "positions": [],
                     "meta": {"winWithoutMult": 5.0, "clusterMult": 2, "globalMult": 1}},
                ]},
                10.0,
            )
            self.state.get_clusters_update_wins()

        win = self.state.win_data["wins"][0]
        self.assertEqual(win["win"], 10.0)
        self.assertEqual(win["meta"]["winWithoutMult"] * win["meta"]["globalMult"], 10.0)
        self.assertEqual(win["meta"]["clusterMult"], 2)

    def test_connection_multiplier_caps_at_512(self):
        self.state.bonus_multiplier = 512
        self.state.bonus_connection_count = 1
        wins = [{"symbol": "A", "win": 1.0, "positions": [],
                 "meta": {"winWithoutMult": 1.0, "clusterMult": 1, "globalMult": 1}}]
        self.state.settle_violent_night_connections(wins)
        self.assertEqual(wins[0]["meta"]["globalMult"], 512)
        self.assertEqual(self.state.bonus_multiplier, 512)

    def test_three_or_more_scatters_award_five_spins(self):
        for count in (3, 4, 5, 6, 7, 49):
            with self.subTest(scatter_count=count):
                self.state.tot_fs = 10
                self.state.bonus_spins_awarded = 10
                self.state.bonus_retriggers = 0
                self.state._seen_scatter_ids = set(range(count))
                self.state.special_syms_on_board = {"scatter": [{"reel": i % 7, "row": i // 7} for i in range(count)]}
                with patch("game_executables.fs_trigger_event") as event:
                    self.state.update_fs_retrigger_amt()
                self.assertEqual(self.state.tot_fs, 15)
                self.assertEqual(self.state.bonus_spins_awarded, 15)
                self.assertEqual(self.state.bonus_retriggers, 1)
                event.assert_called_once_with(self.state, basegame_trigger=False, freegame_trigger=True)

    def test_fewer_than_three_scatters_do_not_retrigger(self):
        for count in (0, 1, 2):
            self.state.bonus_retriggers = 0
            self.state._seen_scatter_ids = set(range(count))
            self.state.special_syms_on_board = {"scatter": [{"reel": i, "row": 2} for i in range(count)]}
            with patch("game_executables.fs_trigger_event") as event:
                self.state.update_fs_retrigger_amt()
            event.assert_not_called()

    def test_retrigger_preserves_multiplier_and_connection_count_in_all_modes(self):
        for mode in ("base", "bonus_buy", "super_free_spins"):
            with self.subTest(mode=mode):
                self.state.betmode = mode
                self.state.tot_fs = 10
                self.state.bonus_spins_awarded = 10
                self.state.bonus_retriggers = 0
                self.state.bonus_multiplier = 8
                self.state.bonus_connection_count = 3
                self.state._seen_scatter_ids = {1, 2, 3, 4, 5}
                self.state.special_syms_on_board = {"scatter": [{"reel": i, "row": 2} for i in range(5)]}
                with patch("game_executables.fs_trigger_event") as event:
                    self.state.update_fs_retrigger_amt()
                self.assertEqual(self.state.bonus_multiplier, 8)
                self.assertEqual(self.state.bonus_connection_count, 3)
                self.assertEqual(self.state.tot_fs, 15)
                event.assert_called_once_with(self.state, basegame_trigger=False, freegame_trigger=True)

    def test_retrigger_is_limited_to_three_per_bonus_round(self):
        self.state.bonus_retriggers = 3
        self.state._seen_scatter_ids = {1, 2, 3}
        with patch("game_executables.fs_trigger_event") as event:
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.tot_fs, 10)
        event.assert_not_called()

    def test_scatter_identity_is_counted_once_across_tumbles(self):
        class FakeSymbol:
            def __init__(self, scatter):
                self.scatter = scatter
            def check_attribute(self, key):
                return key == "scatter" and self.scatter

        first = FakeSymbol(True)
        self.state.board = [[first]]
        self.state.reset_scatter_spin()
        self.state.observe_scatter_symbols()
        self.state.board = [[first]]
        self.state.observe_scatter_symbols()
        self.assertEqual(self.state.count_unique_scatter_symbols(), 1)

        second = FakeSymbol(True)
        self.state.board = [[first, second]]
        self.state.observe_scatter_symbols()
        self.assertEqual(self.state.count_unique_scatter_symbols(), 2)

    def test_feature_event_padding_does_not_shift_stored_scatter_coordinates(self):
        original = [{"reel": 2, "row": 3}, {"reel": 5, "row": 1}]
        self.state.special_syms_on_board = {"scatter": original}
        emitted = []

        def fake_event(state, **kwargs):
            copied = state.special_syms_on_board["scatter"]
            for position in copied:
                position["row"] += 1
            emitted.append((copied, kwargs))

        with patch("game_executables.fs_trigger_event", side_effect=fake_event):
            self.state.emit_scatter_feature_event(basegame_trigger=False, freegame_trigger=True)

        self.assertEqual(original, [{"reel": 2, "row": 3}, {"reel": 5, "row": 1}])
        self.assertEqual([p["row"] for p in emitted[0][0]], [4, 2])
        self.assertIs(self.state.special_syms_on_board["scatter"], original)

    def test_retrigger_does_not_mutate_or_remove_scatter_symbols(self):
        class FakeSymbol:
            def check_attribute(self, key):
                return key == "scatter"
        scatter_a, scatter_b = FakeSymbol(), FakeSymbol()
        self.state.board = [[scatter_a], [scatter_b]]
        self.state.special_syms_on_board = {"scatter": [{"reel": 0, "row": 1}, {"reel": 1, "row": 3}]}
        self.state._seen_scatter_ids = {id(scatter_a), id(scatter_b)}
        self.state._seen_scatter_objects = {id(scatter_a): scatter_a, id(scatter_b): scatter_b}
        before_board = [list(reel) for reel in self.state.board]
        before_positions = [dict(pos) for pos in self.state.special_syms_on_board["scatter"]]
        with patch("game_executables.fs_trigger_event"):
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.board, before_board)
        self.assertEqual(self.state.special_syms_on_board["scatter"], before_positions)
        self.assertIs(self.state.board[0][0], scatter_a)
        self.assertIs(self.state.board[1][0], scatter_b)

    def test_every_forced_freegame_distribution_defines_scatter_triggers(self):
        config = self.state.config
        for mode in config.bet_modes:
            for distribution in mode.get_distributions():
                if distribution._conditions.get("force_freegame"):
                    self.assertIn("scatter_triggers", distribution._conditions)
                    self.assertTrue(distribution._conditions["scatter_triggers"])
                    self.assertTrue(all(
                        4 <= count <= self.state.config.num_reels and trigger_count >= 1
                        for count, trigger_count in distribution._conditions["scatter_triggers"].items()
                    ))

    def test_forced_scatter_counts_never_exceed_forceable_reels(self):
        # Pinned SDK force_special_board selects each reel at most once.
        # Both 7-reel strips contain Scatter stops on every reel, so 7 is
        # the maximum forceable count; 8 would loop indefinitely.
        config = self.state.config
        for mode in config.bet_modes:
            for distribution in mode.get_distributions():
                scatter_triggers = distribution._conditions.get("scatter_triggers", {})
                self.assertTrue(all(4 <= count <= config.num_reels for count in scatter_triggers))
        for reelstrip_id in ("BR0", "FR0"):
            reelstrip = config.reels[reelstrip_id]
            forceable_reels = sum(
                any(symbol == "S" for symbol in reel)
                for reel in reelstrip
            )
            self.assertEqual(forceable_reels, config.num_reels)

    def test_config_exposes_only_three_approved_purchase_modes(self):
        self.assertEqual(
            [(mode.get_name(), mode.get_cost()) for mode in self.state.config.bet_modes],
            [("base", 1.0), ("bonus_buy", 50.0), ("super_free_spins", 100.0)],
        )

    def test_reel_strips_use_only_approved_internal_symbol_codes(self):
        allowed = {"A", "K", "Q", "J", "MASK", "RAVEN", "W", "S"}
        reels_dir = Path(__file__).resolve().parents[1] / "reels"
        for filename in ("BR0.csv", "FR0.csv"):
            with (reels_dir / filename).open(newline="", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
            self.assertTrue(rows, filename)
            self.assertTrue(all(len(row) == 7 for row in rows), filename)
            found = {symbol for row in rows for symbol in row}
            self.assertTrue(found.issubset(allowed), f"{filename}: unexpected {found - allowed}")
            self.assertTrue(found.intersection({"W", "S"}), filename)

    def test_natural_base_draw_does_not_reroll_four_scatters(self):
        self.state.gametype = self.state.config.basegame_type
        self.state.get_current_betmode_distributions = lambda: type(
            "Distribution", (), {"get_win_criteria": lambda self: None}
        )()
        self.state.get_current_distribution_conditions = lambda: {"force_freegame": False}
        calls = []
        self.state.create_board_reelstrips = lambda: calls.append("draw")
        self.state.observe_scatter_symbols = lambda: calls.append("observe")
        with patch("gamestate.reveal_event") as reveal:
            self.state.draw_board()
        self.assertEqual(calls, ["draw", "observe"])
        reveal.assert_called_once_with(self.state)

    def test_natural_bonus_uses_four_unique_scatters_across_cascades(self):
        self.state.gametype = self.state.config.basegame_type
        # run_spin keeps repeat=True while feature checks happen; repeat is
        # only cleared later by check_repeat after the round is settled.
        self.state.repeat = True
        self.state._seen_scatter_ids = {1, 2, 3, 4}
        self.assertTrue(self.state.check_fs_condition())
        self.assertTrue(self.state.check_freespin_entry())

    def test_free_spin_retrigger_requires_three_or_more_unique_scatters(self):
        self.state.gametype = self.state.config.freegame_type
        self.state.bonus_retriggers = 0
        for count, expected in ((0, False), (1, False), (2, False), (3, True), (4, True), (5, True), (7, True), (49, True)):
            self.state._seen_scatter_ids = set(range(count))
            self.assertEqual(self.state.check_fs_condition(), expected)

    def test_regular_retrigger_preserves_multiplier_progression(self):
        self.state.betmode = "bonus_buy"
        self.state.bonus_connection_count = 4
        self.state.bonus_multiplier = 16
        self.state.global_multiplier = 16
        self.state._seen_scatter_ids = {1, 2, 3, 4, 5}
        with patch("game_executables.fs_trigger_event"), patch(
            "game_executables.update_global_mult_event"
        ) as multiplier_event:
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.bonus_multiplier, 16)
        self.assertEqual(self.state.bonus_connection_count, 4)
        self.assertEqual(self.state.global_multiplier, 16)
        multiplier_event.assert_not_called()

    def test_super_retrigger_preserves_multiplier_progression(self):
        self.state.betmode = "super_free_spins"
        self.state.bonus_connection_count = 4
        self.state.bonus_multiplier = 16
        self.state._seen_scatter_ids = {1, 2, 3}
        with patch("game_executables.fs_trigger_event"):
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.bonus_multiplier, 16)
        self.assertEqual(self.state.bonus_connection_count, 4)

    def test_natural_bonus_reels_exist_for_every_base_distribution(self):
        config = self.state.config
        base_mode = next(mode for mode in config.bet_modes if mode.get_name() == "base")
        for distribution in base_mode.get_distributions():
            self.assertIn(
                config.freegame_type,
                distribution._conditions["reel_weights"],
                msg=f"Base criterion {distribution._criteria} cannot enter Free Spins",
            )

    def test_force_keys_remain_mutable_across_multiple_sdk_batches(self):
        mode = self.state.config.bet_modes[0]
        mode.set_force_keys()
        mode.add_force_key("scatter")
        mode.lock_force_keys()
        self.assertIsInstance(mode.get_force_keys(), list)
        mode.add_force_key("wild")
        mode.lock_force_keys()
        self.assertEqual(mode.get_force_keys(), ["scatter", "wild"])

    def test_sdk_paytable_uses_rgs_tenth_unit_payout_increments(self):
        for (cluster_size, symbol), payout in self.state.config.paytable.items():
            payout_hundredths = payout * 100
            self.assertAlmostEqual(payout_hundredths, round(payout_hundredths), places=8)
            self.assertEqual(
                round(payout_hundredths) % 10,
                0,
                msg=f"{symbol} cluster {cluster_size} must pay in 0.10x units",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
