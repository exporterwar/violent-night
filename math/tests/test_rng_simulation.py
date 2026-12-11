import unittest
import random

from violent_night.rng import generate_grid, make_symbol_drawer
from violent_night.simulation import simulate_base_game


class RngTests(unittest.TestCase):
    def test_iid_board_generation_fails_closed_without_approved_weights(self):
        with self.assertRaisesRegex(ValueError, "approved symbol weights are not configured"):
            generate_grid(random.Random(12345))

    def test_weighted_draw_fails_closed_without_approved_weights(self):
        with self.assertRaisesRegex(ValueError, "approved symbol weights are not configured"):
            make_symbol_drawer(random.Random(7))

    def test_generated_grid_fails_closed_without_approved_weights(self):
        with self.assertRaisesRegex(ValueError, "approved symbol weights are not configured"):
            generate_grid(random.Random(1))

    def test_paid_simulation_is_blocked_until_numeric_calibration_is_approved(self):
        with self.assertRaisesRegex(RuntimeError, "all seven numeric paytables"):
            simulate_base_game(100, 987)

    def test_invalid_spin_count_rejected_before_calibration_gate(self):
        with self.assertRaises(ValueError):
            simulate_base_game(0, 1)


if __name__ == "__main__":
    unittest.main()
