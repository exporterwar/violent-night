"""VIOLENT NIGHT SDK executable hooks.

The pinned SDK evaluates and removes all board wins together. This adapter
settles their payout progression by individual connection in a stable order.
"""
from game_calculations import GameCalculations
from src.events.events import fs_trigger_event


class GameExecutables(GameCalculations):
    def reset_violent_night_feature_state(self):
        self.bonus_multiplier = 2 if getattr(self, "betmode", "") == "super_free_spins" else 1
        self.bonus_connection_count = 0
        self.bonus_spins_awarded = 0
        self.bonus_retriggers = 0

    def reset_book(self):
        super().reset_book()
        self.reset_violent_night_feature_state()

    def reset_fs_spin(self):
        super().reset_fs_spin()
        # Super Free Spins retain their multiplier across retriggers. Natural
        # Bonus and Regular Bonus Buy reset to activation-only at each retrigger.
        if getattr(self, "betmode", "") != "super_free_spins":
            self.bonus_multiplier = 1
            self.bonus_connection_count = 0
        self.bonus_spins_awarded = self.tot_fs

    def settle_violent_night_connections(self, wins):
        """Apply feature multiplier once per winning cluster, low payout first."""
        ordered = sorted(
            wins,
            key=lambda win: (
                float(win.get("meta", {}).get("winWithoutMult", 0))
                * float(win.get("meta", {}).get("clusterMult", 1)),
                win.get("symbol", ""),
                tuple((p["reel"], p["row"]) for p in win.get("positions", [])),
            ),
        )
        for win in ordered:
            base_win = (
                float(win.get("meta", {}).get("winWithoutMult", 0))
                * float(win.get("meta", {}).get("clusterMult", 1))
            )
            if self.bonus_connection_count == 0 and self.betmode != "super_free_spins":
                applied_multiplier = 1  # activation-only first connection
            else:
                applied_multiplier = self.bonus_multiplier
            win["meta"]["globalMult"] = applied_multiplier
            win["win"] = base_win * applied_multiplier
            self.bonus_connection_count += 1
            self.bonus_multiplier = min(max(2, applied_multiplier * 2), 512)

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter"):
        """Interim final-board hook; cascade-wide unique Scatter logic is pending."""
        scatter_count = self.count_special_symbols(scatter_key)
        if scatter_count not in (3, 4) or self.bonus_retriggers >= 3:
            return
        self.tot_fs += 5
        self.bonus_spins_awarded += 5
        self.bonus_retriggers += 1
        if self.betmode != "super_free_spins":
            self.bonus_multiplier = 1
            self.bonus_connection_count = 0
        fs_trigger_event(self, freegame_trigger=True, basegame_trigger=False)
