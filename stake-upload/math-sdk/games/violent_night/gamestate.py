"""VIOLENT NIGHT SDK round state."""
from src.events.events import reveal_event
from game_override import GameStateOverride


class GameState(GameStateOverride):
    """SDK lifecycle adapter; the SDK owns book generation and serialization."""

    def draw_board(self, emit_event=True, trigger_symbol="scatter"):
        """Draw one natural Base Game board without the SDK's anti-Scatter reroll.

        Paid Bonus Buy modes still use the SDK's forced-Scatter board path.
        The owner-approved Natural Bonus must remain possible from ordinary
        base reels, including four or more Scatters on the initial reveal.
        """
        conditions = self.get_current_distribution_conditions()
        if conditions["force_freegame"] and self.gametype == self.config.basegame_type:
            super().draw_board(emit_event=emit_event, trigger_symbol=trigger_symbol)
        else:
            self.create_board_reelstrips()
            if emit_event:
                reveal_event(self)
        self.observe_scatter_symbols()

    def tumble_game_board(self):
        super().tumble_game_board()
        self.observe_scatter_symbols()

    def update_freespin(self):
        # Each Free Spin has its own unique-Scatter observation window.
        self.reset_scatter_spin()
        super().update_freespin()

    def should_continue_cascades(self):
        """Continue tumbling while the current board evaluation paid a win."""
        return self.win_data["totalWin"] > 0 and not self.wincap_triggered

    def should_start_freespins(self):
        """A round that has reached the max-win cap cannot enter a new feature."""
        return (
            not self.wincap_triggered
            and self.check_fs_condition()
            and self.check_freespin_entry()
        )

    def run_spin(self, sim, simulation_seed=None):
        self.reset_seed(sim, simulation_seed)
        self.repeat = True
        while self.repeat:
            self.reset_book()
            self.draw_board()
            self.get_clusters_update_wins()
            self.emit_tumble_win_events()

            while self.should_continue_cascades():
                self.tumble_game_board()
                self.get_clusters_update_wins()
                self.emit_tumble_win_events()

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            if self.should_start_freespins():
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

            while self.should_continue_cascades():
                self.tumble_game_board()
                self.get_clusters_update_wins()
                self.emit_tumble_win_events()

            self.set_end_tumble_event()
            self.win_manager.update_gametype_wins(self.gametype)

            if not self.wincap_triggered and self.check_fs_condition():
                self.update_fs_retrigger_amt()

        self.end_freespin()
