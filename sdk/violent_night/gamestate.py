"""VIOLENT NIGHT SDK round state."""
from game_override import GameStateOverride


class GameState(GameStateOverride):
    """SDK lifecycle adapter; the SDK owns book generation and serialization."""

    def run_spin(self, sim, simulation_seed=None):
        self.reset_seed(sim, simulation_seed)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board()
            self.get_clusters_update_wins()
            self.emit_tumble_win_events()

            while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
                self.tumble_game_board()
                self.get_clusters_update_wins()
                self.emit_tumble_win_events()

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            if self.check_fs_condition() and self.check_freespin_entry():
                self.run_freespin_from_base()

            self.evaluate_finalwin()
            self.check_repeat()
        self.imprint_wins()

    def run_freespin(self):
        self.reset_fs_spin()
        # A reached round cap terminates the feature immediately.
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board()
            self.get_clusters_update_wins()
            self.emit_tumble_win_events()

            winning_cascades = int(self.win_data["totalWin"] > 0)
            while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
                self.tumble_game_board()
                self.get_clusters_update_wins()
                self.emit_tumble_win_events()
                winning_cascades += int(self.win_data["totalWin"] > 0)

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            # Apply growth only after all cascades in this spin have settled.
            self.grow_violent_night_bonus_multiplier(winning_cascades)

            # Do not award additional spins after the round has reached its cap.
            if not self.wincap_triggered:
                self.collect_violent_night_chasers()
                if self.check_fs_condition():
                    self.update_fs_retrigger_amt()

        self.end_freespin()
