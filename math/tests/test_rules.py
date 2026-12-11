import unittest
from dataclasses import replace

from violent_night.rules import DEFAULT_RULES, SymbolKind, payout_for, payout_hundredths_for


class RulesTests(unittest.TestCase):
    def test_owner_approved_v1_parameters(self):
        r = DEFAULT_RULES
        self.assertEqual((r.rows, r.columns, r.minimum_cluster), (7, 7, 5))
        self.assertEqual(r.target_rtp, .965)
        self.assertEqual(r.max_win_x, 50_000)
        self.assertEqual((r.bonus_buy_cost_x, r.super_free_spins_cost_x), (50, 100))
        self.assertEqual(r.bonus_spins, 10)
        self.assertEqual(r.bonus_multiplier_cap, 512)
        self.assertIsNone(r.cascade_limit)

    def test_exact_v1_symbol_inventory_has_seven_paying_symbols_and_scatter(self):
        symbols = {symbol.id: symbol.kind for symbol in DEFAULT_RULES.symbols}
        self.assertEqual(set(symbols), {"A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "SCATTER"})
        self.assertEqual(sum(kind is SymbolKind.PAY for kind in symbols.values()), 7)
        self.assertIs(symbols["SCATTER"], SymbolKind.SCATTER)
        self.assertNotIn("WILD", symbols)
        self.assertTrue(all(symbol.weight is None for symbol in DEFAULT_RULES.symbols))
        self.assertFalse(DEFAULT_RULES.calibration_approved)

    def test_owner_approved_paytable_has_all_77_exact_entries(self):
        self.assertEqual(len(DEFAULT_RULES.paytable), 7)
        self.assertEqual(sum(len(tiers) for _, tiers in DEFAULT_RULES.paytable), 77)
        self.assertEqual(payout_hundredths_for("RAVEN", 5), 75)
        self.assertEqual(payout_hundredths_for("K", 5), 25)
        self.assertEqual(payout_hundredths_for("SKULL", 7), 175)
        self.assertEqual(payout_for("RAVEN", 5), .75)
        self.assertEqual(payout_for("A", 49), 20.0)
        self.assertEqual(payout_for("SKULL", 49), 150.0)

    def test_paytable_stores_only_integer_hundredths(self):
        self.assertTrue(all(
            isinstance(amount, int) and not isinstance(amount, bool)
            for _, tiers in DEFAULT_RULES.paytable
            for _, amount in tiers
        ))

    def test_rules_reject_float_paytable_amounts(self):
        invalid = replace(DEFAULT_RULES, paytable=(("A", ((5, 20),)),))
        with self.assertRaisesRegex(ValueError, "integer hundredths"):
            invalid.validate()

    def test_paytable_has_no_scatter_or_wild_entry(self):
        symbols = {symbol_id for symbol_id, _ in DEFAULT_RULES.paytable}
        self.assertEqual(symbols, {"A", "K", "Q", "J", "MASK", "RAVEN", "SKULL"})
        self.assertNotIn("SCATTER", symbols)
        self.assertNotIn("WILD", symbols)

    def test_nonwinning_cluster_and_scatter_return_zero(self):
        self.assertEqual(payout_for("A", 4), 0)
        self.assertEqual(payout_for("SCATTER", 20), 0)

    def test_custom_test_paytable_can_exercise_payout_function(self):
        test_rules = replace(DEFAULT_RULES, paytable=(("A", ((5, .20),)),))
        self.assertEqual(payout_hundredths_for("A", 5, test_rules), 20)
        self.assertEqual(payout_for("A", 5, test_rules), .20)
        self.assertEqual(payout_for("A", 4, test_rules), 0)

    def test_unknown_wild_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unknown symbol"):
            payout_for("WILD", 20)


if __name__ == "__main__":
    unittest.main()
