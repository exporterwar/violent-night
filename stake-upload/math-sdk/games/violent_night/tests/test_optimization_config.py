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
        self.assertEqual(set(conditions), {"wincap", "0", "freegame", "basegame"})
        total = sum(item["rtp"] for item in conditions.values())
        self.assertAlmostEqual(total, self.config.rtp, places=9)

    def test_bonus_buy_and_super_free_spins_each_target_mode_rtp(self):
        for mode in ("bonus_buy", "super_free_spins"):
            conditions = self.config.opt_params[mode]["conditions"]
            self.assertEqual(set(conditions), {"freegame"})
            self.assertAlmostEqual(conditions["freegame"]["rtp"], self.config.rtp)

    def test_run_entry_point_remains_safely_gated(self):
        from pathlib import Path
        run_source = Path(__file__).parents[1].joinpath("run.py").read_text()
        self.assertIn("SDK_RULES_PARITY_VERIFIED = False", run_source)
        self.assertIn("if not SDK_RULES_PARITY_VERIFIED", run_source)


if __name__ == "__main__":
    unittest.main()
