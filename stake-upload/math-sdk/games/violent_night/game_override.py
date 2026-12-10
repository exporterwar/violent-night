"""VIOLENT NIGHT SDK override layer."""
from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def assign_special_sym_function(self):
        # All special symbols are declarative; no Chaser symbol exists.
        return None

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.bonus_spins_awarded = self.tot_fs

    def check_repeat(self) -> None:
        """Use SDK criteria/forced-feature checks without biasing zero-win outcomes."""
        super().check_repeat()
