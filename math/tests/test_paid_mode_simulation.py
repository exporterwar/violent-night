import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class PaidModeSimulationTests(unittest.TestCase):
    def test_base_mode_reproducible(self):
        first = simulate_paid_mode(SimulationMode.BASE, 100, 456)
        second = simulate_paid_mode(SimulationMode.BASE, 100, 456)
        self.assertEqual(first, second)
        self.assertEqual(first.total_wager_x, 100)
        self.assertGreaterEqual(first.ci95_high, first.ci95_low)

    def test_bonus_buy_uses_100x_denominator(self):
        report = simulate_paid_mode("bonus_buy", 20, 789)
        self.assertEqual(report.wager_per_round_x, 100)
        self.assertEqual(report.total_wager_x, 2000)
        self.assertEqual(report.bonus_rounds_triggered, 20)

    def test_super_spin_prices_and_multipliers_are_locked_at_entry_layer(self):
        from violent_night.paid_modes import start_super_spin
        from violent_night.settlement import PaidMode
        one = start_super_spin(PaidMode.SUPER_SPIN_1)
        two = start_super_spin(PaidMode.SUPER_SPIN_2)
        self.assertEqual((one.wager_x, one.starting_multiplier), (250, 32))
        self.assertEqual((two.wager_x, two.starting_multiplier), (1000, 128))

    def test_super_spin_multiplier_doubles_only_after_connection_and_caps_at_512(self):
        from violent_night.paid_modes import advance_super_spin_multiplier
        self.assertEqual(advance_super_spin_multiplier(32, True), 64)
        self.assertEqual(advance_super_spin_multiplier(64, True), 128)
        self.assertEqual(advance_super_spin_multiplier(128, True), 256)
        self.assertEqual(advance_super_spin_multiplier(256, True), 512)
        self.assertEqual(advance_super_spin_multiplier(512, True), 512)
        self.assertEqual(advance_super_spin_multiplier(128, False), 128)

    def test_super_spin_continues_on_connection_until_win_cap(self):
        from violent_night.paid_modes import should_continue_super_spin
        self.assertTrue(should_continue_super_spin(True, 49_999))
        self.assertFalse(should_continue_super_spin(False, 100))
        self.assertFalse(should_continue_super_spin(True, 50_000))

    def test_super_spin_simulations_use_mode_cost_and_report_played_spins(self):
        one = simulate_paid_mode(SimulationMode.SUPER_SPIN_1, 30, 123)
        two = simulate_paid_mode(SimulationMode.SUPER_SPIN_2, 30, 124)
        self.assertEqual(one.wager_per_round_x, 250)
        self.assertEqual(two.wager_per_round_x, 1000)
        self.assertEqual(one.total_wager_x, 7500)
        self.assertEqual(two.total_wager_x, 30000)
        self.assertGreaterEqual(one.super_spin_spins_played, 30)
        self.assertGreaterEqual(two.super_spin_spins_played, 30)
        self.assertLessEqual(one.maximum_round_win_x, 50_000)
        self.assertLessEqual(two.maximum_round_win_x, 50_000)

    def test_invalid_round_count(self):
        with self.assertRaises(ValueError):
            simulate_paid_mode("base", 0, 1)


if __name__ == "__main__":
    unittest.main()
