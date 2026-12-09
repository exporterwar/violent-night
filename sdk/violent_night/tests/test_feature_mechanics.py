"""Deterministic feature-hook tests against the pinned SDK runtime."""
import unittest
from unittest.mock import patch

from game_config import GameConfig
from gamestate import GameState


class FakeBook:
    def __init__(self):
        self.events = []

    def add_event(self, event):
        self.events.append(event)


class FeatureMechanicsTests(unittest.TestCase):
    def setUp(self):
        self.state = GameState(GameConfig())
        self.state.book = FakeBook()
        self.state.reset_violent_night_feature_state()
        self.state.tot_fs = 10
        self.state.bonus_spins_awarded = 10

    def test_multiplier_grows_by_winning_cascades_and_caps_at_512(self):
        self.state.grow_violent_night_bonus_multiplier(3)
        self.assertEqual(self.state.bonus_multiplier, 5)
        self.assertEqual(self.state.book.events[-1]["multiplier"], 5)
        self.state.bonus_multiplier = 510
        self.state.grow_violent_night_bonus_multiplier(5)
        self.assertEqual(self.state.bonus_multiplier, 512)

    def test_nonwinning_spin_does_not_grow_multiplier(self):
        self.state.grow_violent_night_bonus_multiplier(0)
        self.assertEqual(self.state.bonus_multiplier, 2)
        self.assertEqual(self.state.book.events, [])

    def test_freegame_cluster_calculation_uses_persistent_bonus_multiplier(self):
        self.state.gametype = self.state.config.freegame_type
        self.state.bonus_multiplier = 32
        with patch("game_calculations.Cluster.get_clusters", return_value=[]), \
             patch("game_calculations.Cluster.evaluate_clusters", return_value=(
                 self.state.board, {"totalWin": 0, "wins": []}, 0
             )) as evaluate, \
             patch("game_calculations.Cluster.record_cluster_wins"):
            self.state.get_clusters_update_wins()
        self.assertEqual(evaluate.call_args.kwargs["global_multiplier"], 32)

    def test_basegame_cluster_calculation_keeps_sdk_global_multiplier(self):
        self.state.gametype = self.state.config.basegame_type
        self.state.global_multiplier = 7
        with patch("game_calculations.Cluster.get_clusters", return_value=[]), \
             patch("game_calculations.Cluster.evaluate_clusters", return_value=(
                 self.state.board, {"totalWin": 0, "wins": []}, 0
             )) as evaluate, \
             patch("game_calculations.Cluster.record_cluster_wins"):
            self.state.get_clusters_update_wins()
        self.assertEqual(evaluate.call_args.kwargs["global_multiplier"], 7)

    def test_partial_chaser_collection_emits_progress_without_awarding_spins(self):
        self.state.count_special_symbols = lambda key: 2
        self.state.collect_violent_night_chasers()
        self.assertEqual(self.state.tot_fs, 10)
        self.assertEqual(self.state.chasers_collected, 2)
        self.assertEqual(self.state.book.events[-1], {
            "index": 0,
            "type": "violentNightChaser",
            "collected": 2,
            "total": 2,
            "spinsAwarded": 0,
        })

    def test_five_chasers_award_three_spins_and_keep_remainder(self):
        self.state.count_special_symbols = lambda key: 7
        self.state.collect_violent_night_chasers()
        self.assertEqual(self.state.tot_fs, 13)
        self.assertEqual(self.state.bonus_spins_awarded, 13)
        self.assertEqual(self.state.chasers_collected, 2)
        self.assertEqual(self.state.book.events[-1]["type"], "violentNightChaser")
        self.assertEqual(self.state.book.events[-1]["spinsAwarded"], 3)

    def test_chaser_award_respects_total_thirty_spin_cap(self):
        self.state.tot_fs = 29
        self.state.bonus_spins_awarded = 29
        self.state.count_special_symbols = lambda key: 10
        self.state.collect_violent_night_chasers()
        self.assertEqual(self.state.tot_fs, 30)
        self.assertEqual(self.state.bonus_spins_awarded, 30)
        self.assertEqual(self.state.book.events[-1]["spinsAwarded"], 1)

    def test_scatter_retrigger_awards_five_spins(self):
        self.state.count_special_symbols = lambda key: 3
        with patch("game_executables.fs_trigger_event") as event:
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.tot_fs, 15)
        self.assertEqual(self.state.bonus_spins_awarded, 15)
        event.assert_called_once_with(
            self.state, freegame_trigger=True, basegame_trigger=False
        )

    def test_any_three_or_more_scatters_award_exactly_five_spins(self):
        for scatter_count in (3, 6, 9, 20):
            self.state.tot_fs = 10
            self.state.bonus_spins_awarded = 10
            self.state.count_special_symbols = lambda key, n=scatter_count: n
            with patch("game_executables.fs_trigger_event") as event:
                self.state.update_fs_retrigger_amt()
            self.assertEqual(self.state.tot_fs, 15)
            self.assertEqual(self.state.bonus_spins_awarded, 15)
            event.assert_called_once_with(
                self.state, freegame_trigger=True, basegame_trigger=False
            )

    def test_scatter_retrigger_does_not_exceed_thirty_spin_cap(self):
        self.state.tot_fs = 28
        self.state.bonus_spins_awarded = 28
        self.state.count_special_symbols = lambda key: 4
        with patch("game_executables.fs_trigger_event") as event:
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.tot_fs, 30)
        self.assertEqual(self.state.bonus_spins_awarded, 30)
        event.assert_called_once()

    def test_fewer_than_three_scatters_do_not_retrigger(self):
        self.state.count_special_symbols = lambda key: 2
        with patch("game_executables.fs_trigger_event") as event:
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.tot_fs, 10)
        event.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
