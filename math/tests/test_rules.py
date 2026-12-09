import unittest
from violent_night.rules import DEFAULT_RULES, payout_for


class RulesTests(unittest.TestCase):
    def test_locked_parameters(self):
        r = DEFAULT_RULES
        self.assertEqual((r.rows, r.columns), (7, 7))
        self.assertEqual(r.target_rtp, .965)
        self.assertEqual(r.max_win_x, 50_000)
        self.assertEqual(r.bonus_buy_cost_x, 100)
        self.assertEqual((r.super_spin_1_multiplier, r.super_spin_2_multiplier), (32, 128))
        self.assertEqual((r.super_spin_1_cost_x, r.super_spin_2_cost_x), (250, 1000))
        self.assertEqual(r.super_spin_multiplier_cap, 512)

    def test_paytable_tiers(self):
        self.assertEqual(payout_for("A", 4), 0)
        self.assertEqual(payout_for("A", 5), .20)
        self.assertEqual(payout_for("RAVEN", 48), 80)
        self.assertEqual(payout_for("RAVEN", 49), 160)

    def test_special_symbols_do_not_pay(self):
        self.assertEqual(payout_for("WILD", 20), 0)
        self.assertEqual(payout_for("SCATTER", 20), 0)


if __name__ == "__main__":
    unittest.main()
