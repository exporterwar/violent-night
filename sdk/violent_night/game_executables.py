"""VIOLENT NIGHT SDK executable hooks.

This adapter remains provisional until per-connection payout parity is verified
against the pinned SDK's Cluster result/event contract.
"""
from game_calculations import GameCalculations
from src.events.events import fs_trigger_event


class GameExecutables(GameCalculations):
    def reset_violent_night_feature_state(self):
        self.bonus_multiplier = 2 if getattr(self, "betmode", "") == "super_free_spins" else 1
        self.bonus_spins_awarded = 0
        self.bonus_retriggers = 0

    def reset_book(self):
        super().reset_book()
        self.reset_violent_night_feature_state()

    def reset_fs_spin(self):
        super().reset_fs_spin()
        self.reset_violent_night_feature_state()
        self.bonus_spins_awarded = self.tot_fs

    def grow_violent_night_bonus_multiplier(self, winning_cascades: int):
        """Legacy cascade-level hook; not yet equivalent to approved connection logic.

        Do not use its output for final books until the SDK calculation adapter
        applies multiplier progression per individual winning cluster.
        """
        if winning_cascades <= 0:
            return
        previous = self.bonus_multiplier
        self.bonus_multiplier = min(self.bonus_multiplier + winning_cascades, 512)
        if self.bonus_multiplier != previous:
            self.book.add_event({
                "index": len(self.book.events),
                "type": "violentNightBonusMultiplier",
                "multiplier": self.bonus_multiplier,
            })

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter"):
        """SDK interim hook: exact 3/4 final-board Scatter count, max 3 awards.

        Cascade-wide unique Scatter accounting still requires a pinned-SDK
        lifecycle override; this final-board implementation is not production
        parity and must not be used to generate publishable books.
        """
        scatter_count = self.count_special_symbols(scatter_key)
        if scatter_count not in (3, 4) or self.bonus_retriggers >= 3:
            return
        self.tot_fs += 5
        self.bonus_spins_awarded += 5
        self.bonus_retriggers += 1
        fs_trigger_event(
            self, freegame_trigger=True, basegame_trigger=False
        )
