import unittest

from violent_night.bonus import BonusState
from violent_night.bonus_features import BonusFeatureState
from violent_night.bonus_round import settle_bonus_spin
from violent_night.cascade import CascadeResult, CascadeStep
from violent_night.evaluator import Win
from violent_night.grid import Grid, Position
from violent_night.settlement import PaidMode


class BonusRoundTests(unittest.TestCase):
    def board(self):
        return Grid([["A"] * 7 for _ in range(7)])

    def result(self, payouts=(100, 200), scatters=0):
        grid = self.board()
        wins = tuple(Win("A", (Position(0, i),), 5, payout) for i, payout in enumerate(payouts))
        steps = (CascadeStep(1, wins, (), grid, sum(payouts) / 100.0, scatters),) if wins else ()
        return CascadeResult(grid, steps, sum(payouts) / 100.0, grid, False, scatters, scatters if scatters >= 3 else 0)

    def test_connection_multiplier_applied_and_progresses_for_next_spin(self):
        bonus = BonusState(True, "natural_bonus", 2, 10, 0)
        out = settle_bonus_spin(
            bonus, BonusFeatureState(1, 0, "natural_bonus"),
            self.result((100, 200)), 1,
        )
        self.assertEqual(out.settlement.awarded_win_x, 5)
        self.assertEqual(out.features.multiplier, 4)
        self.assertEqual(out.features.connection_count, 2)
        self.assertEqual(out.bonus.spins_remaining, 1)

    def test_three_or_more_scatters_retrigger_and_preserve_natural_multiplier(self):
        for count in (3, 4, 5, 7, 49):
            with self.subTest(scatter_count=count):
                bonus = BonusState(True, "natural_bonus", 1, 10, 0)
                feature = BonusFeatureState(8, 3, "natural_bonus")
                out = settle_bonus_spin(bonus, feature, self.result((), scatters=count), 1)
                self.assertTrue(out.bonus.active)
                self.assertEqual(out.bonus.spins_remaining, 5)
                self.assertEqual(out.bonus.retriggers, 1)
                self.assertEqual(out.features.multiplier, 8)
                self.assertEqual(out.features.connection_count, 3)

    def test_fewer_than_three_scatters_do_not_retrigger(self):
        bonus = BonusState(True, "natural_bonus", 1, 10, 0)
        out = settle_bonus_spin(
            bonus, BonusFeatureState(8, 3, "natural_bonus"),
            self.result((), scatters=2), 1,
        )
        self.assertFalse(out.bonus.active)
        self.assertEqual(out.bonus.retriggers, 0)
        self.assertEqual(out.features.multiplier, 8)

    def test_regular_bonus_buy_multiplier_carries_on_retrigger(self):
        bonus = BonusState(True, "bonus_buy", 1, 10, 0)
        feature = BonusFeatureState(16, 4, "bonus_buy")
        out = settle_bonus_spin(bonus, feature, self.result((), scatters=5), 1)
        self.assertEqual(out.features.multiplier, 16)
        self.assertEqual(out.features.connection_count, 4)
        self.assertEqual(out.bonus.spins_remaining, 5)

    def test_super_free_spins_multiplier_carries_on_retrigger(self):
        bonus = BonusState(True, "super_free_spins", 1, 10, 0)
        feature = BonusFeatureState(8, 3, "super_free_spins")
        out = settle_bonus_spin(bonus, feature, self.result((), scatters=4), 1)
        self.assertEqual(out.features.multiplier, 8)
        self.assertEqual(out.features.connection_count, 3)
        self.assertEqual(out.bonus.spins_remaining, 5)

    def test_cumulative_round_cap_applies(self):
        bonus = BonusState(True, "natural_bonus", 2, 10, 0)
        out = settle_bonus_spin(
            bonus, BonusFeatureState(4, 1, "natural_bonus"),
            self.result((10000,)), 1, previous_round_win_x=49_950,
            paid_mode=PaidMode.BASE,
        )
        self.assertEqual(out.settlement.awarded_win_x, 50)
        self.assertTrue(out.settlement.capped)


    def test_pre_settled_cap_result_does_not_award_retrigger(self):
        bonus = BonusState(True, "natural_bonus", 2, 10, 0)
        grid = self.board()
        cap_result = CascadeResult(
            grid, (), 0.0, grid, False,
            unique_scatter_count=3,
            retrigger_scatter_count=0,
            stopped_by_cap=True,
            settled_payout_x=100.0,
        )
        out = settle_bonus_spin(
            bonus,
            BonusFeatureState(512, 10, "natural_bonus"),
            cap_result,
            1,
            previous_round_win_x=49_950,
            paid_mode=PaidMode.BASE,
            pre_settled=(100.0, BonusFeatureState(512, 11, "natural_bonus")),
        )
        self.assertEqual(out.settlement.awarded_win_x, 50.0)
        self.assertTrue(out.settlement.capped)
        self.assertEqual(out.bonus.retriggers, 0)
        self.assertEqual(out.bonus.spins_remaining, 1)


if __name__ == "__main__":
    unittest.main()
