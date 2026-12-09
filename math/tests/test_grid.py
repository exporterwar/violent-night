import unittest

from violent_night.grid import Grid, Position, find_clusters


class GridTests(unittest.TestCase):
    def test_rejects_empty_and_ragged_grids(self):
        with self.assertRaises(ValueError):
            Grid([])
        with self.assertRaises(ValueError):
            Grid([[1, 2], [3]])

    def test_dimensions_and_neighbours(self):
        grid = Grid([[1, 2], [3, 4]])
        self.assertEqual((grid.height, grid.width), (2, 2))
        self.assertEqual(set(grid.neighbours(Position(0, 0))),
                         {Position(1, 0), Position(0, 1)})

    def test_finds_orthogonal_components(self):
        grid = Grid([["A", "A", "B"], ["B", "A", "B"], ["A", "B", "B"]])
        clusters = find_clusters(grid, minimum_size=3)
        self.assertEqual(len(clusters), 2)
        self.assertEqual({c.symbol for c in clusters}, {"A", "B"})
        self.assertEqual(sorted(len(c.positions) for c in clusters), [3, 4])

    def test_diagonals_are_not_connected_by_default(self):
        grid = Grid([["A", "B"], ["B", "A"]])
        self.assertEqual(find_clusters(grid, 2), ())

    def test_minimum_size_is_configurable(self):
        grid = Grid([["A", "A"], ["B", "B"]])
        self.assertEqual(len(find_clusters(grid, 2)), 2)
        self.assertEqual(find_clusters(grid, 3), ())

    def test_custom_diagonal_adjacency(self):
        grid = Grid([["A", "B"], ["B", "A"]])
        diagonal = ((-1, -1), (-1, 1), (1, -1), (1, 1))
        self.assertEqual(len(find_clusters(grid, 2, diagonal)), 2)

    def test_invalid_parameters(self):
        grid = Grid([["A"]])
        with self.assertRaises(ValueError):
            find_clusters(grid, 0)
        with self.assertRaises(ValueError):
            find_clusters(grid, 1, ())


if __name__ == "__main__":
    unittest.main()
