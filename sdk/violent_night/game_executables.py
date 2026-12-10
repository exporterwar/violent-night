"""VIOLENT NIGHT SDK executable hooks.

The pinned SDK evaluates/removes board wins simultaneously. This adapter
settles per-connection bonus multipliers and tracks Scatter object identity
across a complete spin's cascade chain.
"""
from game_calculations import GameCalculations
from src.events.events import fs_trigger_event


class GameExecutables(GameCalculations):
    def reset_violent_night_feature_state(self):
        self.bonus_multiplier = 2 if getattr(self, "betmode", "") == "super_free_spins" else 1
        self.bonus_connection_count = 0
        self.bonus_spins_awarded = 0
        self.bonus_retriggers = 0
        self._seen_scatter_ids = set()
        self._seen_scatter_objects = {}
        self._scatter_positions_seen = []

    def reset_scatter_spin(self):
        """Start a new spin's unique-Scatter observation window."""
        self._seen_scatter_ids = set()
        self._seen_scatter_objects = {}
        self._scatter_positions_seen = []

    def observe_scatter_symbols(self):
        """Count each Scatter object once, even when it survives a tumble."""
        if not hasattr(self, "_seen_scatter_ids"):
            self.reset_scatter_spin()
        for reel, symbols in enumerate(self.board):
            for row, symbol in enumerate(symbols):
                if symbol.check_attribute("scatter"):
                    identity = id(symbol)
                    if identity not in self._seen_scatter_ids:
                        self._seen_scatter_ids.add(identity)
                        # Retain a strong reference so Python cannot recycle id()
                        # for a newly-refilled Scatter later in this same spin.
                        self._seen_scatter_objects[identity] = symbol
                        self._scatter_positions_seen.append({"reel": reel, "row": row})

    def count_unique_scatter_symbols(self):
        return len(self._seen_scatter_ids)

    def reset_book(self):
        super().reset_book()
        self.reset_violent_night_feature_state()

    def reset_fs_spin(self):
        super().reset_fs_spin()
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
                applied_multiplier = 1
            else:
                applied_multiplier = self.bonus_multiplier
            win["meta"]["globalMult"] = applied_multiplier
            win["win"] = base_win * applied_multiplier
            self.bonus_connection_count += 1
            self.bonus_multiplier = min(max(2, applied_multiplier * 2), 512)

    def check_fs_condition(self, scatter_key: str = "scatter") -> bool:
        """Natural trigger threshold uses unique Scatters seen in this spin."""
        unique_scatters = self.count_unique_scatter_symbols()
        if self.gametype == self.config.basegame_type:
            return unique_scatters >= 4 and not self.repeat
        return unique_scatters in (3, 4) and self.bonus_retriggers < 3

    def check_freespin_entry(self, scatter_key: str = "scatter") -> bool:
        """Honor SDK forced-freegame distributions with cascade-wide Scatter count."""
        # Natural bonuses are valid in ordinary Base Game distributions too;
        # forced-freegame distributions cover the paid Bonus Buy modes.
        return self.count_unique_scatter_symbols() >= 4

    def emit_scatter_feature_event(self, *, basegame_trigger: bool, freegame_trigger: bool) -> None:
        """Emit padded Scatter positions without mutating SDK board metadata.

        The pinned SDK event helper increments row values in-place when padding
        is enabled. Pass detached position dictionaries so repeated retriggers
        cannot progressively shift the stored Scatter coordinates.
        """
        original_positions = self.special_syms_on_board.get("scatter", [])
        self.special_syms_on_board["scatter"] = [dict(position) for position in original_positions]
        try:
            fs_trigger_event(
                self,
                basegame_trigger=basegame_trigger,
                freegame_trigger=freegame_trigger,
            )
        finally:
            self.special_syms_on_board["scatter"] = original_positions

    def update_freespin_amount(self, scatter_key: str = "scatter") -> None:
        """Award exactly ten spins for a natural trigger or forced Bonus Buy."""
        if self.count_unique_scatter_symbols() < 4:
            raise RuntimeError("Natural Bonus requires four unique Scatters in the full cascade chain")
        self.tot_fs = 10
        self.emit_scatter_feature_event(basegame_trigger=True, freegame_trigger=False)

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter") -> None:
        """Award +5 after the spin cascade; triggering Scatters stay on board.

        The SDK tumble removes only symbols marked by winning clusters.
        Scatters do not form paying clusters, so they remain in place while
        winning connections disappear and refill. This hook runs after the
        full cascade chain has finished.
        """
        count = self.count_unique_scatter_symbols()
        if count not in (3, 4) or self.bonus_retriggers >= 3:
            return

        self.tot_fs += 5
        self.bonus_spins_awarded += 5
        self.bonus_retriggers += 1

        # Regular Bonus restarts progression; Super Free Spins preserves it.
        if self.betmode != "super_free_spins":
            self.bonus_multiplier = 1
            self.bonus_connection_count = 0

        # The triggering Scatters are still visible on the current board.
        self.emit_scatter_feature_event(basegame_trigger=False, freegame_trigger=True)
