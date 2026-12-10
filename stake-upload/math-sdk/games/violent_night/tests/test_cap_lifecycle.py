import unittest

from gamestate import GameState


class CapLifecycleTests(unittest.TestCase):
    class StateStub:
        def __init__(self, capped, fs_condition=True, fs_entry=True):
            self.wincap_triggered = capped
            self.fs_condition = fs_condition
            self.fs_entry = fs_entry

        def check_fs_condition(self):
            return self.fs_condition

        def check_freespin_entry(self):
            return self.fs_entry

    def test_round_cap_prevents_natural_bonus_entry(self):
        state = self.StateStub(capped=True)
        self.assertFalse(GameState.should_start_freespins(state))

    def test_uncapped_round_can_enter_feature_when_trigger_is_valid(self):
        state = self.StateStub(capped=False)
        self.assertTrue(GameState.should_start_freespins(state))

    def test_feature_entry_still_requires_both_trigger_checks(self):
        self.assertFalse(
            GameState.should_start_freespins(
                self.StateStub(capped=False, fs_condition=False, fs_entry=True)
            )
        )
        self.assertFalse(
            GameState.should_start_freespins(
                self.StateStub(capped=False, fs_condition=True, fs_entry=False)
            )
        )


if __name__ == "__main__":
    unittest.main()
