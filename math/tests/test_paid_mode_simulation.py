import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class PaidModeSimulationTests(unittest.TestCase):
    def test_only_owner_approved_v1_modes_are_exposed(self):
        self.assertEqual(
            {mode.value for mode in SimulationMode},
            {"base", "bonus_buy", "super_free_spins"},
        )

    def test_all_v1_paid_modes_fail_closed_on_legacy_wild_reels(self):
        for mode in SimulationMode:
            with self.subTest(mode=mode):
                with self.assertRaisesRegex(ValueError, "unknown symbols.*WILD"):
                    simulate_paid_mode(mode, 1, 456)

    def test_invalid_round_count(self):
        with self.assertRaises(ValueError):
            simulate_paid_mode("base", 0, 1)


if __name__ == "__main__":
    unittest.main()
