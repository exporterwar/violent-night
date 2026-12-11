import unittest

from violent_night.paid_modes import start_bonus_buy, start_super_free_spins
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


if __name__ == "__main__":
    unittest.main()
