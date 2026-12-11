import unittest

from violent_night.chaser import (
    CHASER_PAYOUT_CAP_X, ChaserState, disable_chaser_after_settlement,
    interrupt_chaser_for_natural_bonus, settle_chaser_connections, start_chaser,
)
from violent_night.cascade import CascadeResult, CascadeStep
from violent_night.evaluator import Win
from violent_night.grid import Grid, Position


class ChaserTests(unittest.TestCase):
    def cascades(self, payouts=()):
        grid = Grid([["A"] * 7 for _ in range(7)])
        wins = tuple(
            Win("A", (Position(0, index),), 5, payout)
            for index, payout in enumerate(payouts)
        )
        steps = (CascadeStep(1, wins, (), grid, sum(payouts) / 100.0),) if wins else ()
        return CascadeResult(grid, steps, sum(payouts) / 100.0, grid, False, 0)

    def test_purchase_starts_fresh_at_one_x(self):
        self.assertEqual(start_chaser(), ChaserState())

    def test_first_connection_activates_then_second_pays_at_two_x(self):
        paid, state = settle_chaser_connections(self.cascades((100, 200)), start_chaser())
        self.assertEqual(paid, 4)
        self.assertEqual(state.multiplier, 4)
        self.assertEqual(state.connection_count, 2)
        self.assertTrue(state.active)

    def test_no_win_does_not_disable_chaser(self):
        paid, state = settle_chaser_connections(self.cascades(), start_chaser())
        self.assertEqual(paid, 0)
        self.assertTrue(state.active)
        self.assertEqual(state.connection_count, 0)

    def test_player_disable_happens_after_settlement_and_preserves_progress(self):
        paid, state = settle_chaser_connections(self.cascades((100, 200)), start_chaser())
        stopped = disable_chaser_after_settlement(state)
        self.assertEqual(paid, 4)
        self.assertFalse(stopped.active)
        self.assertEqual(stopped.paid_win_x, 4)
        self.assertEqual(stopped.multiplier, 4)
        self.assertEqual(start_chaser(), ChaserState())

    def test_chaser_cap_clips_last_connection_and_ends_feature(self):
        starting = ChaserState(True, 512, 8, CHASER_PAYOUT_CAP_X - 3)
        paid, state = settle_chaser_connections(self.cascades((100,)), starting)
        self.assertEqual(paid, 3)
        self.assertFalse(state.active)
        self.assertEqual(state.paid_win_x, CHASER_PAYOUT_CAP_X)

    def test_natural_bonus_interrupt_discards_chaser_state(self):
        active = ChaserState(True, 128, 7, 950)
        self.assertEqual(
            interrupt_chaser_for_natural_bonus(active),
            ChaserState(False, 1, 0, 0.0),
        )

    def test_inactive_chaser_cannot_settle_more_connections(self):
        with self.assertRaises(ValueError):
            settle_chaser_connections(self.cascades((100,)), ChaserState(active=False))


if __name__ == "__main__":
    unittest.main()
