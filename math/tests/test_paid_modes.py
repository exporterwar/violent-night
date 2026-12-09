import unittest

from violent_night.paid_modes import (
    disable_chaser_after_settlement, settle_chaser_connections, start_bonus_buy,
    start_chaser, start_super_free_spins,
)
from violent_night.settlement import PaidMode


class PaidModeEntryTests(unittest.TestCase):
    def test_regular_bonus_buy_cost_and_start(self):
        entry = start_bonus_buy()
        self.assertEqual(entry.mode, PaidMode.BONUS_BUY)
        self.assertEqual(entry.wager_x, 50)
        self.assertTrue(entry.bonus.active)
        self.assertEqual(entry.bonus.spins_remaining, 10)
        self.assertEqual(entry.starting_multiplier, 1)

    def test_super_free_spins_cost_and_start(self):
        entry = start_super_free_spins()
        self.assertEqual(entry.mode, PaidMode.SUPER_FREE_SPINS)
        self.assertEqual(entry.wager_x, 100)
        self.assertEqual(entry.bonus.spins_remaining, 10)
        self.assertEqual(entry.starting_multiplier, 2)

    def test_chaser_first_connection_activates_second_pays_two_x(self):
        state = start_chaser()
        result = settle_chaser_connections(state, (1, 2))
        self.assertEqual(result.payout_x, 4)
        self.assertEqual(result.state.connection_count, 2)
        self.assertEqual(result.state.multiplier, 4)

    def test_chaser_no_win_keeps_feature_active(self):
        state = start_chaser()
        result = settle_chaser_connections(state, ())
        self.assertTrue(result.state.active)
        self.assertEqual(result.payout_x, 0)

    def test_chaser_disable_preserves_settled_state(self):
        state = settle_chaser_connections(start_chaser(), (1, 2)).state
        disabled = disable_chaser_after_settlement(state)
        self.assertFalse(disabled.active)
        self.assertEqual(disabled.winning_payout_x, 4)

    def test_chaser_cap_pays_only_remaining_amount_and_ends(self):
        state = start_chaser()
        from dataclasses import replace
        state = replace(state, connection_count=1, multiplier=512, winning_payout_x=9_999)
        result = settle_chaser_connections(state, (10,))
        self.assertEqual(result.payout_x, 1)
        self.assertTrue(result.ended_by_cap)
        self.assertFalse(result.state.active)


if __name__ == "__main__":
    unittest.main()
