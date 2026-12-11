import unittest

from violent_night.bonus_features import (
    BonusConnectionTracker, BonusFeatureState, settle_bonus_connections, start_bonus_features,
)
from violent_night.cascade import CascadeResult, CascadeStep
from violent_night.evaluator import Win
from violent_night.grid import Grid, Position


class BonusFeatureTests(unittest.TestCase):
    def grid(self):
        return Grid([["A"] * 7 for _ in range(7)])

    def cascades(self, payouts):
        grid = self.grid()
        wins = tuple(Win("A", (Position(0, i),), 5, payout) for i, payout in enumerate(payouts))
        step = CascadeStep(1, wins, (), grid, sum(payouts) / 100.0)
        return CascadeResult(grid, (step,), sum(payouts) / 100.0, grid, False, 0)

    def test_natural_bonus_starts_blank_one_x(self):
        self.assertEqual(start_bonus_features("natural_bonus").multiplier, 1)

    def test_first_connection_pays_one_x_and_second_pays_two_x(self):
        feature = start_bonus_features("natural_bonus")
        paid, updated = settle_bonus_connections(self.cascades((100, 200)), feature)
        self.assertEqual(paid, 5)
        self.assertEqual(updated.multiplier, 4)
        self.assertEqual(updated.connection_count, 2)

    def test_multiple_connections_sorted_lowest_payout_first(self):
        paid, updated = settle_bonus_connections(
            self.cascades((400, 100, 200)), start_bonus_features("bonus_buy")
        )
        # Connections pay in ascending base-payout order: 1x, 2x, then 4x.
        self.assertEqual(paid, 21)
        self.assertEqual(updated.multiplier, 8)

    def test_super_free_spins_starts_at_two_x_and_first_connection_pays(self):
        paid, updated = settle_bonus_connections(
            self.cascades((1, 2)), start_bonus_features("super_free_spins")
        )
        self.assertEqual(paid, 10)
        self.assertEqual(updated.multiplier, 8)

    def test_multiplier_stops_at_512(self):
        feature = BonusFeatureState(512, 7, "natural_bonus")
        _, updated = settle_bonus_connections(self.cascades((100, 100)), feature)
        self.assertEqual(updated.multiplier, 512)


    def test_tracker_stops_after_multiplier_adjusted_cap(self):
        feature = BonusFeatureState(512, 9, "super_free_spins")
        tracker = BonusConnectionTracker(feature, payout_cap_x=50.0)
        win = Win("A", (Position(0, 0),), 5, 20)

        step_payout, should_stop = tracker.settle_step((win,))

        self.assertEqual(step_payout, 50.0)
        self.assertTrue(should_stop)
        self.assertEqual(tracker.total_adjusted_payout_x, 50.0)
        self.assertEqual(tracker.feature.multiplier, 512)
        self.assertEqual(tracker.feature.connection_count, 10)

    def test_tracker_clips_only_final_simultaneous_connection_to_remaining_cap(self):
        feature = BonusFeatureState(512, 9, "super_free_spins")
        tracker = BonusConnectionTracker(feature, payout_cap_x=150.0)
        wins = (
            Win("K", (Position(0, 1),), 5, 0.20),
            Win("A", (Position(0, 0),), 5, 0.20),
        )

        step_payout, should_stop = tracker.settle_step(wins)

        # Stable low-to-high ordering pays A first (102.4x), then clips K
        # to the remaining 47.6x. Both simultaneous connections advance state.
        self.assertAlmostEqual(step_payout, 150.0)
        self.assertTrue(should_stop)
        self.assertAlmostEqual(tracker.total_adjusted_payout_x, 150.0)
        self.assertEqual(tracker.feature.multiplier, 512)
        self.assertEqual(tracker.feature.connection_count, 11)

    def test_tracker_with_remaining_cap_below_first_connection_clips_first(self):
        tracker = BonusConnectionTracker(
            BonusFeatureState(4, 2, "natural_bonus"),
            payout_cap_x=3.0,
        )
        win = Win("A", (Position(0, 0),), 5, 1.0)

        step_payout, should_stop = tracker.settle_step((win,))

        self.assertEqual(step_payout, 3.0)
        self.assertTrue(should_stop)
        self.assertEqual(tracker.total_adjusted_payout_x, 3.0)
        self.assertEqual(tracker.feature.multiplier, 8)
        self.assertEqual(tracker.feature.connection_count, 3)


if __name__ == "__main__":
    unittest.main()
