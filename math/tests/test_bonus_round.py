import unittest

from violent_night.bonus import BonusState
from violent_night.bonus_features import BonusFeatureState
from violent_night.bonus_round import settle_bonus_spin
from violent_night.cascade import CascadeResult, CascadeStep
from violent_night.grid import Grid
from violent_night.settlement import PaidMode


class BonusRoundTests(unittest.TestCase):
    def board(self, symbol="A"):
        cells = [symbol] + ["A"] * 48
        return Grid([cells[i:i + 7] for i in range(0, 49, 7)])

    def result(self, payout=10, final=None, cascade_count=2):
        grid = final or self.board()
        steps = tuple(
            CascadeStep(i + 1, (), (), grid, payout / cascade_count)
            for i in range(cascade_count)
        )
        return CascadeResult(grid, steps, payout, grid, False)

    def test_start_multiplier_applies_and_growth_is_for_next_spin(self):
        bonus = BonusState(True, "bonus", 2, 10, 0)
        out = settle_bonus_spin(bonus, BonusFeatureState(2, 0), self.result(10), 1)
        self.assertEqual(out.multiplier_used, 2)
        self.assertEqual(out.settlement.awarded_win_x, 20)
        self.assertEqual(out.features.multiplier, 4)
        self.assertEqual(out.bonus.spins_remaining, 1)

    def test_final_spin_retrigger_keeps_bonus_active(self):
        bonus = BonusState(True, "bonus", 1, 10, 0)
        grid = self.board()
        cells = [list(row) for row in grid.rows]
        cells[0][:3] = ["SCATTER"] * 3
        final = Grid(cells)
        out = settle_bonus_spin(
            bonus, BonusFeatureState(2, 0), self.result(0, final, 1), 1
        )
        self.assertTrue(out.bonus.active)
        self.assertEqual(out.bonus.spins_remaining, 4)

    def test_cumulative_round_cap_applies(self):
        bonus = BonusState(True, "bonus", 2, 10, 0)
        out = settle_bonus_spin(
            bonus, BonusFeatureState(2, 0), self.result(100), 1,
            previous_round_win_x=49_950,
        )
        self.assertEqual(out.settlement.awarded_win_x, 50)
        self.assertTrue(out.settlement.capped)

    def test_inactive_bonus_rejected(self):
        with self.assertRaises(ValueError):
            settle_bonus_spin(BonusState(), BonusFeatureState(), self.result(), 1)


if __name__ == "__main__":
    unittest.main()
