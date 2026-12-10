import unittest

from violent_night.calibration import build_candidate_reel_sets
from violent_night.simulation import SimulationMode, simulate_paid_mode


class SimulationTests(unittest.TestCase):
    def test_v1_paid_modes_are_available_and_chaser_is_not_simulated(self):
        modes = {mode.value for mode in SimulationMode}
        self.assertTrue({"base", "bonus_buy", "super_free_spins"}.issubset(modes))
        self.assertNotIn("bonus_chaser", modes)
        # Historical Super Spin diagnostics are retained as separate legacy modes.
        self.assertTrue({"super_spin_1", "super_spin_2"}.issubset(modes))

    def test_bonus_buy_report_uses_actual_50x_wager_denominator(self):
        report = simulate_paid_mode("bonus_buy", rounds=3, seed=20261210)
        self.assertEqual(report.wager_per_round_x, 50.0)
        self.assertEqual(report.total_wager_x, 150.0)
        self.assertEqual(report.bonus_rounds_triggered, 3)
        self.assertEqual(report.reel_sets_used, "BR0+FR0")
        self.assertGreaterEqual(report.feature_entry_board_return_x, 0)
        self.assertAlmostEqual(report.observed_rtp_percent, report.observed_rtp * 100)
        self.assertAlmostEqual(report.base_game_return_x + report.free_spin_return_x, report.total_return_x)
        self.assertLessEqual(report.minimum_round_win_x, report.p50_round_win_x)
        self.assertLessEqual(report.p50_round_win_x, report.p99_round_win_x)
        self.assertLessEqual(report.p99_round_win_x, report.maximum_round_win_x)
        self.assertEqual(report.target_return_per_round_x, 50.0 * 0.965)
        self.assertGreaterEqual(report.fraction_return_at_or_below_target, 0.0)
        self.assertLessEqual(report.fraction_return_at_or_below_target, 1.0)
        self.assertGreaterEqual(report.bonus_spins_played, 1)
        self.assertLessEqual(report.bonus_spins_played, 75)

    def test_super_free_spins_report_uses_actual_100x_wager_denominator(self):
        report = simulate_paid_mode("super_free_spins", rounds=2, seed=20261211)
        self.assertEqual(report.wager_per_round_x, 100.0)
        self.assertEqual(report.total_wager_x, 200.0)
        self.assertEqual(report.bonus_rounds_triggered, 2)
        self.assertEqual(report.reel_sets_used, "BR0+FR0")
        self.assertGreaterEqual(report.feature_entry_board_return_x, 0)
        self.assertGreaterEqual(report.bonus_spins_played, 1)
        self.assertLessEqual(report.bonus_spins_played, 50)

    def test_simulation_accepts_non_publishing_candidate_reel_sets(self):
        candidate = build_candidate_reel_sets(
            {
                "A": 15, "K": 15, "Q": 15,
                "J": 15, "MASK": 15, "RAVEN": 15,
            },
            seed=20261210,
        )
        first = simulate_paid_mode(
            "bonus_buy", rounds=3, seed=20261211, reel_strips=candidate
        )
        second = simulate_paid_mode(
            "bonus_buy", rounds=3, seed=20261211, reel_strips=candidate
        )
        self.assertEqual(first, second)
        self.assertEqual(first.rounds, 3)
        self.assertEqual(first.wager_per_round_x, 50.0)

    def test_seeded_base_simulation_is_reproducible(self):
        first = simulate_paid_mode("base", rounds=25, seed=20261212)
        second = simulate_paid_mode("base", rounds=25, seed=20261212)
        self.assertEqual(first, second)
        self.assertEqual(first.total_wager_x, 25.0)


if __name__ == "__main__":
    unittest.main()
