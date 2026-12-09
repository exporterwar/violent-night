import unittest

from violent_night.bonus import BonusState
from violent_night.bonus_features import (
    BonusFeatureConfig, BonusFeatureState, count_chasers,
    process_bonus_spin, start_bonus_features,
)
from violent_night.grid import Grid


class BonusFeatureTests(unittest.TestCase):
    def test_bonus_starts_at_two_x(self):
        self.assertEqual(start_bonus_features().multiplier, 2)

    def test_multiplier_increases_per_winning_cascade(self):
        bonus = BonusState(True, "bonus", 8, 10, 0)
        updated, feature = process_bonus_spin(
            bonus, start_bonus_features(), 0, 3
        )
        self.assertEqual(feature.multiplier, 5)
        self.assertEqual(updated.spins_remaining, 8)

    def test_chasers_accumulate_and_award_spins_at_threshold(self):
        bonus = BonusState(True, "bonus", 8, 10, 0)
        config = BonusFeatureConfig(chasers_required=5, chaser_spin_award=3)
        updated, feature = process_bonus_spin(
            bonus, BonusFeatureState(2, 3), 2, 0, config
        )
        self.assertEqual(feature.chasers_collected, 0)
        self.assertEqual(updated.spins_remaining, 11)
        self.assertEqual(updated.spins_awarded_total, 13)

    def test_chaser_awards_respect_total_spin_cap(self):
        bonus = BonusState(True, "bonus", 8, 29, 0)
        config = BonusFeatureConfig(maximum_spins_awarded=30)
        updated, feature = process_bonus_spin(
            bonus, start_bonus_features(), 10, 0, config
        )
        self.assertEqual(updated.spins_remaining, 9)
        self.assertEqual(updated.spins_awarded_total, 30)
        self.assertEqual(feature.chasers_collected, 0)

    def test_chaser_counter_and_inactive_bonus(self):
        grid = Grid([["CHASER"] * 7 for _ in range(7)])
        self.assertEqual(count_chasers(grid), 49)
        bonus = BonusState()
        feature = start_bonus_features()
        self.assertEqual(process_bonus_spin(bonus, feature, 3, 2), (bonus, feature))

    def test_invalid_feature_config(self):
        with self.assertRaises(ValueError):
            BonusFeatureConfig(chasers_required=0).validate()


if __name__ == "__main__":
    unittest.main()
