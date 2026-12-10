import unittest
from violent_night.rules import DEFAULT_RULES, SymbolKind, payout_for


class RulesTests(unittest.TestCase):
    def test_owner_approved_parameters(self):
        r = DEFAULT_RULES
        self.assertEqual((r.rows, r.columns, r.minimum_cluster), (7, 7, 5))
        self.assertEqual(r.target_rtp, .965)
        self.assertEqual(r.max_win_x, 50_000)
        self.assertEqual((r.bonus_buy_cost_x, r.super_free_spins_cost_x, r.bonus_chaser_cost_x), (50, 100, 4))
        self.assertIsNone(r.cascade_limit)

    def test_exactly_eight_symbols_and_no_chaser_symbol(self):
        self.assertEqual(len(DEFAULT_RULES.symbols), 8)
        self.assertNotIn("CHASER", {symbol.id for symbol in DEFAULT_RULES.symbols})
        self.assertEqual(sum(s.kind is SymbolKind.PAY for s in DEFAULT_RULES.symbols), 6)

    def test_paytable_is_provisional_baseline(self):
        self.assertEqual(payout_for("A", 4), 0)
        self.assertEqual(payout_for("A", 5), .20)
        self.assertEqual(payout_for("RAVEN", 48), 80)
        self.assertEqual(payout_for("RAVEN", 49), 160)

    def test_special_symbols_do_not_pay(self):
        self.assertEqual(payout_for("WILD", 20), 0)
        self.assertEqual(payout_for("SCATTER", 20), 0)


    def test_provisional_paytable_uses_stake_sdk_rgs_tenth_unit_payouts(self):
        for symbol_id, tiers in DEFAULT_RULES.paytable:
            for cluster_size, payout in tiers:
                payout_hundredths = payout * 100
                self.assertAlmostEqual(
                    payout_hundredths,
                    round(payout_hundredths),
                    places=8,
                    msg=f"{symbol_id} cluster {cluster_size}",
                )
                self.assertEqual(
                    round(payout_hundredths) % 10,
                    0,
                    msg=f"{symbol_id} cluster {cluster_size} must pay in 0.10x units",
                )


if __name__ == "__main__":
    unittest.main()
