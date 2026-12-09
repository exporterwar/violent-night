"""VIOLENT NIGHT SDK override layer."""
from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def assign_special_sym_function(self):
        # Chaser collection and bonus multiplier events are intentionally left
        # behind an explicit hook until their exact SDK event lifecycle is tested.
        return None

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.reset_violent_night_feature_state()
