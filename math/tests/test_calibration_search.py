import unittest

from violent_night.calibration_pilot import run_pilot
from violent_night.calibration_search import run_search


class LegacyCalibrationToolsAreDisabledTests(unittest.TestCase):
    def test_wild_era_pilot_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "still contains WILD-era rules"):
            run_pilot(mode="base", rounds=100, seed=1)

    def test_six_symbol_search_fails_closed(self):
        with self.assertRaisesRegex(RuntimeError, "six paying symbols and WILD=3"):
            run_search(population_size=4, generations=1)


if __name__ == "__main__":
    unittest.main()
