import unittest

from violent_night.settlement import PaidMode, mode_wager, settle_win


class SettlementTests(unittest.TestCase):
    def test_approved_paid_mode_costs(self):
        self.assertEqual(mode_wager(PaidMode.BASE), 1.0)
        self.assertEqual(mode_wager(PaidMode.BONUS_BUY), 50.0)
        self.assertEqual(mode_wager(PaidMode.SUPER_FREE_SPINS), 100.0)
        self.assertEqual(mode_wager(PaidMode.BONUS_CHASER), 4.0)

    def test_legacy_super_spin_costs_remain_separate(self):
        self.assertEqual(mode_wager(PaidMode.SUPER_SPIN_1), 250.0)
        self.assertEqual(mode_wager(PaidMode.SUPER_SPIN_2), 1000.0)

    def test_multiplier_applied_to_raw_win(self):
        result = settle_win(PaidMode.BASE, 12.5, 1, multiplier=2)
        self.assertEqual(result.awarded_win_x, 25)
        self.assertFalse(result.capped)

    def test_round_cap_is_cumulative(self):
        result = settle_win(PaidMode.BASE, 100, 1, multiplier=2, previous_round_win_x=49_950)
        self.assertEqual(result.awarded_win_x, 50)
        self.assertTrue(result.capped)

    def test_invalid_values_rejected(self):
        with self.assertRaises(ValueError):
            settle_win(PaidMode.BASE, -1, 1)
        with self.assertRaises(ValueError):
            settle_win(PaidMode.BASE, 1, 0)


if __name__ == "__main__":
    unittest.main()
