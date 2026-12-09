"""VIOLENT NIGHT SDK round state."""
from game_override import GameStateOverride


class GameState(GameStateOverride):
    """SDK lifecycle adapter; the SDK owns book generation and serialization."""

    def draw_board(self, *args, **kwargs):
        super().draw_board(*args, **kwargs)
        self.observe_scatter_symbols()

    def tumble_game_board(self):
        super().tumble_game_board()
        self.observe_scatter_symbols()

    def update_freespin(self):
        # Each Free Spin has its own unique-Scatter observation window.
        self.reset_scatter_spin()
        super().update_freespin()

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
        while self.fs < self.tot_fs and not self.wincap_triggered:
            self.update_freespin()
            self.draw_board()
            self.get_clusters_update_wins()
            self.emit_tumble_win_events()

            while self.win_data["totalWin"] > 0 and not self.wincap_triggered:
                self.tumble_game_board()
                self.get_clusters_update_wins()
                self.emit_tumble_win_events()

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            if not self.wincap_triggered and self.check_fs_condition():
                self.update_fs_retrigger_amt()

        self.end_freespin()
