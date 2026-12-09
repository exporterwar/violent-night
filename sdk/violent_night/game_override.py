"""VIOLENT NIGHT SDK override layer."""
from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def assign_special_sym_function(self):
        # Chaser and Scatter are tracked by the SDK's special-symbol registry.
        # They do not need per-symbol mutation callbacks.
        return None
