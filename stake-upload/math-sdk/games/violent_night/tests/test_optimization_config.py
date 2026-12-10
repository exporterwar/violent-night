"""Validation tests for VIOLENT NIGHT's weighted-LUT target configuration."""
import unittest

from game_config import GameConfig
from game_optimization import OptimizationSetup, _validate_hit_rate_fences
from run import ROUND_COUNTS
from pathlib import Path
import sys

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
PYTHON_MATH_SOURCE = REPOSITORY_ROOT / "math" / "src"
if str(PYTHON_MATH_SOURCE) not in sys.path:
    sys.path.insert(0, str(PYTHON_MATH_SOURCE))

from violent_night.rules import DEFAULT_RULES, SymbolKind, payout_for


class OptimizationConfigTests(unittest.TestCase):
    def setUp(self):
        self.config = GameConfig()
        OptimizationSetup(self.config)

    def test_all_supported_paid_modes_have_optimizer_conditions(self):
        self.assertEqual(
            set(self.config.opt_params),
            {"base", "bonus_buy", "super_free_spins"},
        )

    def test_base_condition_rtp_contributions_sum_to_mode_target(self):
        conditions = self.config.opt_params["base"]["conditions"]
        self.assertEqual(
            list(conditions),
            ["wincap", "freegame", "0", "basegame"],
        )
        total = sum(item["rtp"] for item in conditions.values())
        self.assertAlmostEqual(total, self.config.rtp, places=9)

    def test_base_has_one_last_probability_remainder_fence(self):
        conditions = self.config.opt_params["base"]["conditions"]
        x_fences = [name for name, item in conditions.items() if item.get("hr") == "x"]
        self.assertEqual(x_fences, ["basegame"])
        self.assertAlmostEqual(conditions["freegame"]["hr"], 1.0 / 0.0209)
        self.assertAlmostEqual(conditions["0"]["hr"], 1.0 / 0.4073)
        inferred_wincap_hr = (
            conditions["wincap"]["av_win"] / conditions["wincap"]["rtp"]
        )
        explicit_probability = (
            1.0 / conditions["freegame"]["hr"]
            + 1.0 / conditions["0"]["hr"]
            + 1.0 / inferred_wincap_hr
        )
        self.assertAlmostEqual(1.0 - explicit_probability, 0.57179998, places=8)
        self.assertLessEqual(explicit_probability, 1.0)

    def test_hit_rate_fences_reject_reciprocal_odds_and_missing_remainder(self):
        with self.assertRaisesRegex(ValueError, "sum to"):
            _validate_hit_rate_fences(
                "bad_mode",
                {"feature": {"rtp": 0.5, "hr": 0.5}, "other": {"rtp": 0.465, "hr": "x"}},
                mode_cost=1.0,
            )
        with self.assertRaisesRegex(ValueError, "exactly one"):
            _validate_hit_rate_fences(
                "missing_remainder",
                {"feature": {"rtp": 0.965, "hr": 1.0}},
                mode_cost=1.0,
            )

    def test_all_mode_search_bounds_include_observed_target_to_median_ratios(self):
        # Pilot aggregate ratios: Base 2.1444, Bonus Buy 0.0654,
        # Super Free Spins 0.0424. These are diagnostic guides, not final
        # criterion-level targets; bounds must not exclude the feature modes.
        for mode in ("base", "bonus_buy", "super_free_spins"):
            params = self.config.opt_params[mode]["parameters"]
            self.assertLess(params["min_mean_to_median"], 0.0424)
            self.assertGreater(params["max_mean_to_median"], 2.1444)

    def test_basegame_target_is_not_below_minimum_nonzero_payout(self):
        conditions = self.config.opt_params["base"]["conditions"]
        freegame_probability = 1.0 / conditions["freegame"]["hr"]
        zero_probability = 1.0 / conditions["0"]["hr"]
        wincap_probability = conditions["wincap"]["rtp"] / conditions["wincap"]["av_win"]
        basegame_probability = 1.0 - freegame_probability - zero_probability - wincap_probability
        paying_symbols = [
            symbol.id for symbol in DEFAULT_RULES.symbols
            if symbol.kind is SymbolKind.PAY
        ]
        minimum_nonzero_payout = min(
            payout_for(symbol_id, DEFAULT_RULES.minimum_cluster, DEFAULT_RULES)
            for symbol_id in paying_symbols
        )
        implied_basegame_average = conditions["basegame"]["rtp"] / basegame_probability

        self.assertGreater(basegame_probability, 0.0)
        self.assertGreaterEqual(implied_basegame_average, minimum_nonzero_payout)

    def test_bonus_buy_and_super_free_spins_each_target_mode_rtp(self):
        for mode in ("bonus_buy", "super_free_spins"):
            conditions = self.config.opt_params[mode]["conditions"]
            self.assertEqual(list(conditions), ["freegame"])
            self.assertEqual(conditions["freegame"]["hr"], "x")
            self.assertAlmostEqual(conditions["freegame"]["rtp"], self.config.rtp)

    def test_all_paid_modes_use_owner_approved_10m_round_count(self):
        self.assertEqual(
            ROUND_COUNTS,
            {
                "base": 10_000_000,
                "bonus_buy": 10_000_000,
                "super_free_spins": 10_000_000,
            },
        )

    def test_run_entry_point_remains_safely_gated(self):
        from pathlib import Path
        run_source = Path(__file__).parents[1].joinpath("run.py").read_text()
        self.assertIn("SDK_RULES_PARITY_VERIFIED = False", run_source)
        self.assertIn("if not SDK_RULES_PARITY_VERIFIED", run_source)


if __name__ == "__main__":
    unittest.main()
