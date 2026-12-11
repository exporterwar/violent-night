import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class PaidModeSimulationTests(unittest.TestCase):
    def test_all_approved_modes_fail_closed_on_legacy_wild_reels(self):
        for mode in (
            SimulationMode.BASE,
            SimulationMode.BONUS_BUY,
            SimulationMode.SUPER_FREE_SPINS,
        ):
            with self.subTest(mode=mode):
                with self.assertRaisesRegex(ValueError, "unknown symbols.*WILD"):
                    simulate_paid_mode(mode, 1, 456)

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
