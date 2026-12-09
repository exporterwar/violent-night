import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class PaidModeSimulationTests(unittest.TestCase):
    def test_base_mode_reproducible(self):
        first = simulate_paid_mode(SimulationMode.BASE, 100, 456)
        second = simulate_paid_mode(SimulationMode.BASE, 100, 456)
        self.assertEqual(first, second)
        self.assertEqual(first.total_wager_x, 100)
        self.assertGreaterEqual(first.ci95_high, first.ci95_low)

    def test_bonus_buy_uses_50x_denominator(self):
        report = simulate_paid_mode("bonus_buy", 20, 789)
        self.assertEqual(report.wager_per_round_x, 50)
        self.assertEqual(report.total_wager_x, 1000)
        self.assertEqual(report.bonus_rounds_triggered, 20)

    def test_super_free_spins_uses_100x_denominator(self):
        report = simulate_paid_mode("super_free_spins", 20, 790)
        self.assertEqual(report.wager_per_round_x, 100)
        self.assertEqual(report.total_wager_x, 2000)
        self.assertEqual(report.bonus_rounds_triggered, 20)

    def test_legacy_super_spin_helpers_remain_separate(self):
        from violent_night.paid_modes import start_super_spin
        from violent_night.settlement import PaidMode
        one = start_super_spin(PaidMode.SUPER_SPIN_1)
        two = start_super_spin(PaidMode.SUPER_SPIN_2)
        self.assertEqual((one.wager_x, one.starting_multiplier), (250, 32))
        self.assertEqual((two.wager_x, two.starting_multiplier), (1000, 128))

    def test_invalid_round_count(self):
        with self.assertRaises(ValueError):
            simulate_paid_mode("base", 0, 1)


if __name__ == "__main__":
    unittest.main()
