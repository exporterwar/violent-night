import unittest

from violent_night.bonus import (
    BonusConfig, BonusState, apply_retrigger, consume_bonus_spin,
    detect_bonus_trigger, enter_bonus,
)
from violent_night.grid import Grid


class BonusTests(unittest.TestCase):
    def board_with_scatters(self, count):
        cells = ["A"] * 49
        cells[:count] = ["SCATTER"] * count
        return Grid([cells[i:i + 7] for i in range(0, 49, 7)])

    def test_natural_bonus_triggers_at_four_or_more_and_always_awards_ten(self):
        for count in (4, 5, 6, 7, 49):
            trigger = detect_bonus_trigger(count)
            state = enter_bonus(trigger)
            self.assertTrue(trigger.triggered)
            self.assertEqual((state.mode, state.spins_remaining), ("natural_bonus", 10))

    def test_below_threshold_does_not_trigger(self):
        self.assertFalse(detect_bonus_trigger(3).triggered)

    def test_retrigger_only_exactly_three_or_four(self):
        state = enter_bonus(detect_bonus_trigger(4))
        for count in (3, 4):
            updated = apply_retrigger(state, count)
            self.assertEqual(updated.spins_remaining, 15)
        for count in (0, 2, 5, 6, 9):
            self.assertEqual(apply_retrigger(state, count), state)

    def test_maximum_three_retriggers_per_bonus_round(self):
        state = enter_bonus(detect_bonus_trigger(4))
        for _ in range(3):
            state = apply_retrigger(state, 3)
        self.assertEqual((state.retriggers, state.spins_awarded_total), (3, 25))
        self.assertEqual(apply_retrigger(state, 3), state)

    def test_spin_consumption_closes_bonus_at_zero(self):
        ended = consume_bonus_spin(BonusState(True, "natural_bonus", 1, 10, 0))
        self.assertFalse(ended.active)
        self.assertEqual(ended.spins_remaining, 0)
        self.assertIsNone(ended.mode)

    def test_invalid_config_rejected(self):
        with self.assertRaises(ValueError):
            BonusConfig(retrigger_scatter_counts=(3, 5)).validate()


if __name__ == "__main__":
    unittest.main()
