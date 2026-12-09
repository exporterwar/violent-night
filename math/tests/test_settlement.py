import unittest

from violent_night.settlement import PaidMode, mode_wager, settle_win


class SettlementTests(unittest.TestCase):
    def test_base_and_bonus_buy_wagers(self):
        self.assertEqual(mode_wager(PaidMode.BASE), 1.0)
        self.assertEqual(mode_wager(PaidMode.BONUS_BUY), 100.0)

    def test_super_spin_price_must_be_explicit(self):
        with self.assertRaises(ValueError):
            mode_wager(PaidMode.SUPER_SPIN_1)
        self.assertEqual(mode_wager(PaidMode.SUPER_SPIN_1, super_spin_1_cost_x=250), 250)

    def test_multiplier_applied_to_raw_win(self):
        result = settle_win(PaidMode.BASE, 12.5, 1, multiplier=2)
        self.assertEqual(result.awarded_win_x, 25)
        self.assertFalse(result.capped)

    def test_round_cap_is_cumulative(self):
        result = settle_win(
            PaidMode.BASE, 100, 1, multiplier=2, previous_round_win_x=49_950
        )
        self.assertEqual(result.awarded_win_x, 50)
        self.assertTrue(result.capped)

    def test_invalid_values_rejected(self):
        with self.assertRaises(ValueError):
            settle_win(PaidMode.BASE, -1, 1)
        with self.assertRaises(ValueError):
            settle_win(PaidMode.BASE, 1, 0)


if __name__ == "__main__":
    unittest.main()
