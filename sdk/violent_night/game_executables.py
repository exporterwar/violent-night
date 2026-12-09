"""VIOLENT NIGHT SDK executable hooks."""
from game_calculations import GameCalculations
from game_events import add_chaser_collection_event, add_bonus_multiplier_event
from src.events.events import fs_trigger_event


class GameExecutables(GameCalculations):
    """Feature state and capped retrigger handling."""

    def reset_violent_night_feature_state(self):
        self.bonus_multiplier = 2
        self.chasers_collected = 0
        self.bonus_spins_awarded = 0

    def reset_book(self):
        super().reset_book()
        self.reset_violent_night_feature_state()

    def reset_fs_spin(self):
        super().reset_fs_spin()
        # tot_fs has already been assigned by the base-game trigger.
        self.reset_violent_night_feature_state()
        self.bonus_spins_awarded = self.tot_fs

    def grow_violent_night_bonus_multiplier(self, winning_cascades: int):
        if winning_cascades <= 0:
            return
        previous = self.bonus_multiplier
        self.bonus_multiplier = min(self.bonus_multiplier + winning_cascades, 512)
        if self.bonus_multiplier != previous:
            add_bonus_multiplier_event(self, self.bonus_multiplier)

    def collect_violent_night_chasers(self):
        collected = self.count_special_symbols("chaser")
        if collected <= 0:
            return
        self.chasers_collected += collected
        awards, self.chasers_collected = divmod(self.chasers_collected, 5)
        spins_added = min(awards * 3, max(0, 30 - self.bonus_spins_awarded))
        if spins_added:
            self.tot_fs += spins_added
            self.bonus_spins_awarded += spins_added

        # Emit progress even when fewer than five chasers have accumulated.
        # This lets the client display the collection meter consistently.
        add_chaser_collection_event(
            self, collected, self.chasers_collected, spins_added
        )

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter"):
        """Award +5 spins for 3+ scatters, respecting the 30-spin total cap."""
        scatter_count = self.count_special_symbols(scatter_key)
        if scatter_count < 3:
            return
        spins_added = min(5, max(0, 30 - self.bonus_spins_awarded))
        if not spins_added:
            return
        self.tot_fs += spins_added
        self.bonus_spins_awarded += spins_added
        fs_trigger_event(
            self, freegame_trigger=True, basegame_trigger=False
        )
