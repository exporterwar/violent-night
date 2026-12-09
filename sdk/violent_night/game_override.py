"""VIOLENT NIGHT SDK override layer."""
from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def assign_special_sym_function(self):
        # Chaser is collected after the final board of each completed bonus spin.
        # Scatter handling remains with the SDK's standard freegame lifecycle.
        return None

    def reset_fs_spin(self):
        # Preserve feature state initialized by reset_book; only initialize the
        # total-awarded-spin counter after the SDK has assigned tot_fs.
        super().reset_fs_spin()
        self.bonus_spins_awarded = self.tot_fs

    def check_repeat(self) -> None:
        """Enforce SDK distribution criteria and forced-feature requirements."""
        if self.repeat is False:
            win_criteria = self.get_current_betmode_distributions().get_win_criteria()
            if win_criteria is not None and self.final_win != win_criteria:
                self.repeat = True

            if self.get_current_distribution_conditions()["force_freegame"] and not self.triggered_freegame:
                self.repeat = True

            if self.win_manager.running_bet_win == 0 and self.criteria != "0":
                self.repeat = True
