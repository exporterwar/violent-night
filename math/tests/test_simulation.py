import unittest

from violent_night.simulation import SimulationMode, simulate_paid_mode


class SimulationTests(unittest.TestCase):
    def test_v1_paid_modes_are_available_and_chaser_is_not_simulated(self):
        modes = {mode.value for mode in SimulationMode}
        self.assertTrue({"base", "bonus_buy", "super_free_spins"}.issubset(modes))
        self.assertNotIn("bonus_chaser", modes)
        # Historical Super Spin diagnostics remain separate legacy modes.
        self.assertTrue({"super_spin_1", "super_spin_2"}.issubset(modes))

    def test_all_v1_paid_modes_refuse_legacy_wild_reels(self):
        for mode in ("base", "bonus_buy", "super_free_spins"):
            with self.subTest(mode=mode):
                with self.assertRaisesRegex(ValueError, "unknown symbols.*WILD"):
                    simulate_paid_mode(mode, rounds=1, seed=20261211)

    def test_legacy_super_spin_modes_also_refuse_v1_incompatible_reels(self):
        for mode in ("super_spin_1", "super_spin_2"):
            with self.subTest(mode=mode):
                with self.assertRaisesRegex(ValueError, "unknown symbols.*WILD"):
                    simulate_paid_mode(mode, rounds=1, seed=20261211)


if __name__ == "__main__":
    unittest.main()
