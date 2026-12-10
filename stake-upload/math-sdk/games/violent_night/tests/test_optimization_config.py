"""Validation tests for VIOLENT NIGHT's weighted-LUT target configuration."""
import unittest

from game_config import GameConfig
from game_optimization import OptimizationSetup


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
        self.assertGreater(conditions["freegame"]["hr"], 1)
        self.assertGreater(conditions["0"]["hr"], 1)

    def test_all_mode_search_bounds_include_observed_target_to_median_ratios(self):
        # Pilot aggregate ratios: Base 2.1444, Bonus Buy 0.0654,
        # Super Free Spins 0.0424. These are diagnostic guides, not final
        # criterion-level targets; bounds must not exclude the feature modes.
        for mode in ("base", "bonus_buy", "super_free_spins"):
            params = self.config.opt_params[mode]["parameters"]
            self.assertLess(params["min_mean_to_median"], 0.0424)
            self.assertGreater(params["max_mean_to_median"], 2.1444)

    def test_bonus_buy_and_super_free_spins_each_target_mode_rtp(self):
        for mode in ("bonus_buy", "super_free_spins"):
            conditions = self.config.opt_params[mode]["conditions"]
            self.assertEqual(list(conditions), ["freegame"])
            self.assertEqual(conditions["freegame"]["hr"], "x")
            self.assertAlmostEqual(conditions["freegame"]["rtp"], self.config.rtp)

    def test_run_entry_point_remains_safely_gated(self):
        from pathlib import Path
        run_source = Path(__file__).parents[1].joinpath("run.py").read_text()
        self.assertIn("SDK_RULES_PARITY_VERIFIED = False", run_source)
        self.assertIn("if not SDK_RULES_PARITY_VERIFIED", run_source)


if __name__ == "__main__":
    unittest.main()
