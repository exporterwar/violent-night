import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class SimulationTests(unittest.TestCase):
    def test_v1_paid_modes_are_explicit(self):
        self.assertEqual(
            {mode.value for mode in SimulationMode},
            {"base", "bonus_buy", "super_free_spins", "super_spin_1", "super_spin_2"},
        )

    def test_bonus_buy_report_uses_actual_50x_wager_denominator(self):
        report = simulate_paid_mode("bonus_buy", rounds=3, seed=20261210)
        self.assertEqual(report.wager_per_round_x, 50.0)
        self.assertEqual(report.total_wager_x, 150.0)
        self.assertEqual(report.bonus_rounds_triggered, 3)
        self.assertEqual(report.bonus_spins_played, 30)

    def test_super_free_spins_report_uses_actual_100x_wager_denominator(self):
        report = simulate_paid_mode("super_free_spins", rounds=2, seed=20261211)
        self.assertEqual(report.wager_per_round_x, 100.0)
        self.assertEqual(report.total_wager_x, 200.0)
        self.assertEqual(report.bonus_rounds_triggered, 2)
        self.assertGreaterEqual(report.bonus_spins_played, 20)

    def test_seeded_base_simulation_is_reproducible(self):
        first = simulate_paid_mode("base", rounds=25, seed=20261212)
        second = simulate_paid_mode("base", rounds=25, seed=20261212)
        self.assertEqual(first, second)
        self.assertEqual(first.total_wager_x, 25.0)


if __name__ == "__main__":
    unittest.main()
