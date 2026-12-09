import unittest

from violent_night.paid_modes import start_bonus_buy, start_super_spin
from violent_night.settlement import PaidMode


class PaidModeEntryTests(unittest.TestCase):
    def test_bonus_buy_is_separate_and_costs_100x(self):
        entry = start_bonus_buy()
        self.assertEqual(entry.mode, PaidMode.BONUS_BUY)
        self.assertEqual(entry.wager_x, 100)
        self.assertTrue(entry.bonus.active)
        self.assertEqual(entry.bonus.mode, "bonus_buy")
        self.assertEqual(entry.starting_multiplier, 2)

    def test_super_spin_start_multipliers_are_not_prices(self):
        with self.assertRaises(ValueError):
            start_super_spin(PaidMode.SUPER_SPIN_1)
        one = start_super_spin(PaidMode.SUPER_SPIN_1, super_spin_1_cost_x=200)
        two = start_super_spin(
            PaidMode.SUPER_SPIN_2, super_spin_2_cost_x=500
        )
        self.assertEqual((one.wager_x, one.starting_multiplier), (200, 32))
        self.assertEqual((two.wager_x, two.starting_multiplier), (500, 128))
        self.assertFalse(one.bonus.active)
        self.assertFalse(two.bonus.active)

    def test_rejects_non_super_spin_mode(self):
        with self.assertRaises(ValueError):
            start_super_spin(PaidMode.BASE, super_spin_1_cost_x=10)


if __name__ == "__main__":
    unittest.main()
