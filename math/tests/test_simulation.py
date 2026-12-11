import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class SimulationTests(unittest.TestCase):
    def test_only_three_owner_approved_paid_modes_exist(self):
        self.assertEqual(
            {mode.value for mode in SimulationMode},
            {"base", "bonus_buy", "super_free_spins"},
        )

    def test_all_v1_paid_modes_are_blocked_until_calibration_approval(self):
        for mode in SimulationMode:
            with self.subTest(mode=mode):
                with self.assertRaisesRegex(RuntimeError, "all seven numeric paytables"):
                    simulate_paid_mode(mode, rounds=1, seed=20261211)


if __name__ == "__main__":
    unittest.main()
