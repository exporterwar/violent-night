"""SDK adapter tests for approved multiplier progression and interim retrigger hook."""
import unittest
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

    def test_natural_and_regular_bonus_first_connection_is_activation_only(self):
        self.state.betmode = "base"
        self.state.reset_violent_night_feature_state()
        wins = self.wins()
        self.state.settle_violent_night_connections(wins)
        self.assertEqual([w["win"] for w in wins], [8.0, 4.0])
        self.assertEqual([w["meta"]["globalMult"] for w in wins], [2, 1])
        self.assertEqual(self.state.bonus_multiplier, 4)

    def test_super_free_spins_first_connection_pays_two_x(self):
        self.state.betmode = "super_free_spins"
        self.state.reset_violent_night_feature_state()
        wins = self.wins()
        self.state.settle_violent_night_connections(wins)
        self.assertEqual([w["meta"]["globalMult"] for w in wins], [4, 2])
        self.assertEqual([w["win"] for w in wins], [16.0, 4.0])
        self.assertEqual(self.state.bonus_multiplier, 8)

    def test_connection_multiplier_caps_at_512(self):
        self.state.bonus_multiplier = 512
        self.state.bonus_connection_count = 1
        wins = [{"symbol": "A", "win": 1.0, "positions": [],
                 "meta": {"winWithoutMult": 1.0, "clusterMult": 1, "globalMult": 1}}]
        self.state.settle_violent_night_connections(wins)
        self.assertEqual(wins[0]["meta"]["globalMult"], 512)
        self.assertEqual(self.state.bonus_multiplier, 512)

    def test_exact_three_or_four_scatters_award_five_spins(self):
        for count in (3, 4):
            self.state.tot_fs = 10
            self.state.bonus_spins_awarded = 10
            self.state.bonus_retriggers = 0
            self.state.count_special_symbols = lambda key, n=count: n
            with patch("game_executables.fs_trigger_event") as event:
                self.state.update_fs_retrigger_amt()
            self.assertEqual(self.state.tot_fs, 15)
            self.assertEqual(self.state.bonus_retriggers, 1)
            event.assert_called_once()

    def test_five_or_more_scatters_do_not_retrigger(self):
        for count in (5, 6, 9):
            self.state.bonus_retriggers = 0
            self.state.count_special_symbols = lambda key, n=count: n
            with patch("game_executables.fs_trigger_event") as event:
                self.state.update_fs_retrigger_amt()
            event.assert_not_called()

    def test_retrigger_is_limited_to_three_per_bonus_round(self):
        self.state.bonus_retriggers = 3
        self.state.count_special_symbols = lambda key: 3
        with patch("game_executables.fs_trigger_event") as event:
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.tot_fs, 10)
        event.assert_not_called()

    def test_regular_retrigger_resets_multiplier_progression(self):
        self.state.bonus_connection_count = 4
        self.state.bonus_multiplier = 16
        self.state.count_special_symbols = lambda key: 3
        with patch("game_executables.fs_trigger_event"):
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.bonus_multiplier, 1)
        self.assertEqual(self.state.bonus_connection_count, 0)

    def test_super_retrigger_preserves_multiplier_progression(self):
        self.state.betmode = "super_free_spins"
        self.state.bonus_connection_count = 4
        self.state.bonus_multiplier = 16
        self.state.count_special_symbols = lambda key: 3
        with patch("game_executables.fs_trigger_event"):
            self.state.update_fs_retrigger_amt()
        self.assertEqual(self.state.bonus_multiplier, 16)
        self.assertEqual(self.state.bonus_connection_count, 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
