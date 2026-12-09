import unittest
import random

from violent_night.rng import generate_grid, make_symbol_drawer
from violent_night.simulation import simulate_base_game


class RngTests(unittest.TestCase):
    def test_seed_reproduces_identical_board(self):
        first = generate_grid(random.Random(12345))
        second = generate_grid(random.Random(12345))
        self.assertEqual(first.rows, second.rows)

    def test_weighted_draw_is_reproducible(self):
        a = make_symbol_drawer(random.Random(7))
        b = make_symbol_drawer(random.Random(7))
        self.assertEqual([a() for _ in range(100)], [b() for _ in range(100)])

    def test_generated_grid_has_configured_dimensions(self):
        grid = generate_grid(random.Random(1))
        self.assertEqual((grid.height, grid.width), (7, 7))

    def test_simulation_report_is_reproducible(self):
        first = simulate_base_game(100, 987)
        second = simulate_base_game(100, 987)
        self.assertEqual(first, second)

    def test_invalid_spin_count_rejected(self):
        with self.assertRaises(ValueError):
            simulate_base_game(0, 1)


if __name__ == "__main__":
    unittest.main()
