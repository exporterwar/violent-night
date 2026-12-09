"""Interim SDK adapter tests; not a substitute for full rules parity tests."""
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

    def test_natural_and_regular_bonus_multiplier_starts_at_one(self):
        self.state.betmode = "base"
        self.state.reset_violent_night_feature_state()
        self.assertEqual(self.state.bonus_multiplier, 1)

    def test_super_free_spins_multiplier_starts_at_two(self):
        self.state.betmode = "super_free_spins"
        self.state.reset_violent_night_feature_state()
        self.assertEqual(self.state.bonus_multiplier, 2)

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


if __name__ == "__main__":
    unittest.main(verbosity=2)
