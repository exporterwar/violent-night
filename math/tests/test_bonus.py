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

    def test_below_threshold_does_not_trigger(self):
        trigger = detect_bonus_trigger(self.board_with_scatters(3))
        self.assertFalse(trigger.triggered)
        self.assertEqual(trigger.spins_awarded, 0)

    def test_bonus_threshold_awards_base_spins(self):
        trigger = detect_bonus_trigger(self.board_with_scatters(4))
        state = enter_bonus(trigger)
        self.assertEqual((state.mode, state.spins_remaining), ("bonus", 10))

    def test_super_bonus_has_priority(self):
        trigger = detect_bonus_trigger(self.board_with_scatters(6))
        self.assertEqual((trigger.mode, trigger.spins_awarded),
                         ("super_bonus", 15))

    def test_retrigger_awards_fixed_five_for_any_scatter_count(self):
        state = enter_bonus(detect_bonus_trigger(self.board_with_scatters(4)))
        for scatter_count in (3, 6, 9, 20):
            updated = apply_retrigger(state, scatter_count)
            self.assertEqual(updated.spins_remaining, 15)
            self.assertEqual(updated.spins_awarded_total, 15)
            self.assertEqual(updated.retriggers, 1)

    def test_retrigger_respects_total_award_cap(self):
        config = BonusConfig(maximum_spins_awarded=12)
        state = enter_bonus(detect_bonus_trigger(self.board_with_scatters(4)), config)
        state = apply_retrigger(state, 3, config)
        self.assertEqual(state.spins_awarded_total, 12)
        self.assertEqual(state.spins_remaining, 12)
        self.assertEqual(state.retriggers, 1)
        self.assertEqual(apply_retrigger(state, 3, config), state)

    def test_spin_consumption_closes_bonus_at_zero(self):
        state = BonusState(True, "bonus", 1, 10, 0)
        ended = consume_bonus_spin(state)
        self.assertFalse(ended.active)
        self.assertEqual(ended.spins_remaining, 0)
        self.assertIsNone(ended.mode)

    def test_invalid_config_rejected(self):
        with self.assertRaises(ValueError):
            BonusConfig(bonus_threshold=5, super_bonus_threshold=4).validate()


if __name__ == "__main__":
    unittest.main()
