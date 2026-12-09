"""VIOLENT NIGHT SDK override layer."""
from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def assign_special_sym_function(self):
        # Chaser is collected after the final board of each completed bonus spin.
        # Scatter handling remains with the SDK's standard freegame lifecycle.
        return None

    def reset_fs_spin(self):
        # Initialize the total-awarded-spin counter after SDK assigns tot_fs.
        super().reset_fs_spin()
        self.bonus_spins_awarded = self.tot_fs

    def check_repeat(self) -> None:
        """Run canonical SDK validation, then reject empty non-fixed outcomes."""
        # Preserve SDK criteria/force_freegame checks and repeat_count tracking.
        super().check_repeat()

        if self.repeat is False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is None and self.final_win == 0:
                self.repeat = True
