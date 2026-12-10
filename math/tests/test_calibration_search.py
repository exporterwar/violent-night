import random
import unittest

from violent_night.calibration_search import (
    PAYING_SYMBOLS,
    _crossover,
    _mutate,
    _normalize_positive,
)


class SymbolWeightSearchTests(unittest.TestCase):
    def assert_valid_weights(self, weights):
        self.assertEqual(len(weights), 6)
        self.assertTrue(all(value > 0 for value in weights))
        self.assertEqual(sum(weights), 90)

    def test_largest_remainder_normalization_preserves_positive_sum(self):
        weights = _normalize_positive([1, 2, 3, 4, 5, 6])
        self.assert_valid_weights(weights)

    def test_crossover_preserves_six_positive_integer_weights(self):
        first = (10, 12, 14, 16, 18, 20)
        second = (15, 15, 15, 15, 15, 15)
        child = _crossover(first, second, random.Random(7))
        self.assert_valid_weights(child)

    def test_mutation_transfers_weights_without_changing_total(self):
        parent = (10, 12, 14, 16, 18, 20)
        child = _mutate(parent, random.Random(8), transfers=4)
        self.assert_valid_weights(child)
        self.assertNotEqual(child, parent)

    def test_search_symbol_order_is_the_six_approved_paying_symbols(self):
        self.assertEqual(PAYING_SYMBOLS, ("A", "K", "Q", "J", "MASK", "RAVEN"))


if __name__ == "__main__":
    unittest.main()
