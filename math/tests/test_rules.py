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

    def test_exact_v1_symbol_inventory_has_seven_paying_symbols_and_scatter(self):
        symbols = {symbol.id: symbol.kind for symbol in DEFAULT_RULES.symbols}
        self.assertEqual(set(symbols), {"A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER"})
        self.assertEqual(sum(kind is SymbolKind.PAY for kind in symbols.values()), 7)
        self.assertIs(symbols["SCATTER"], SymbolKind.SCATTER)
        self.assertNotIn("WILD", symbols)
        self.assertTrue(all(symbol.weight is None for symbol in DEFAULT_RULES.symbols))

    def test_existing_six_symbol_paytable_remains_provisional_baseline(self):
        self.assertEqual(payout_for("A", 4), 0)
        self.assertEqual(payout_for("A", 5), .20)
        self.assertEqual(payout_for("RAVEN", 48), 80)
        self.assertEqual(payout_for("RAVEN", 49), 160)

    def test_skull_is_a_pay_symbol_but_fails_closed_without_approved_tiers(self):
        self.assertEqual(payout_for("SKULL", 4), 0)
        with self.assertRaisesRegex(RuntimeError, "no approved numeric paytable"):
            payout_for("SKULL", 5)

    def test_scatter_never_pays_and_unknown_wild_is_rejected(self):
        self.assertEqual(payout_for("SCATTER", 20), 0)
        with self.assertRaisesRegex(ValueError, "Unknown symbol"):
            payout_for("WILD", 20)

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
