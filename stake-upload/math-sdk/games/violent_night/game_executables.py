"""VIOLENT NIGHT SDK executable hooks.

The pinned SDK evaluates/removes board wins simultaneously. This adapter
settles per-connection bonus multipliers and tracks Scatter object identity
across a complete spin's cascade chain.
"""
from game_calculations import GameCalculations
from src.events.events import fs_trigger_event, update_global_mult_event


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
                        self._seen_scatter_objects[identity] = symbol
                        self._scatter_positions_seen.append({"reel": reel, "row": row})

    def count_unique_scatter_symbols(self):
        return len(self._seen_scatter_ids)

    def reset_book(self):
        super().reset_book()
        self.reset_violent_night_feature_state()

    def reset_fs_spin(self):
        """Reset only per-spin Scatter tracking; preserve bonus-wide multiplier state."""
        super().reset_fs_spin()
        # Multiplier progression spans the entire Bonus round in every mode.
        # Retriggers add spins only; they never reset multiplier or connection count.
        # Clear the triggering Base spin's Scatter observations before Free Spins.
        self.reset_scatter_spin()
        self.bonus_spins_awarded = self.tot_fs

    @staticmethod
    def connection_order_key(win):
        """Canonical Q26-Q28 order: base payout, then row-major grid positions.

        SDK coordinates are reel/row. Convert each cell to the owner-approved
        0-based row-major index (row * 7 + reel), sort the indices, and compare
        the resulting position tuples lexicographically. Symbol ID is not a
        tie-break field.
        """
        meta = win.get("meta", {})
        applied_multiplier = float(meta.get("globalMult", 1))
        final_payout = float(win.get("win", 0))
        base_payout = (
            final_payout / applied_multiplier
            if applied_multiplier > 0
            else float(meta.get("winWithoutMult", 0)) * float(meta.get("clusterMult", 1))
        )
        positions = tuple(sorted(
            int(position["row"]) * 7 + int(position["reel"])
            for position in win.get("positions", [])
        ))
        return (base_payout, positions)

    def settle_violent_night_connections(self, wins):
        """Apply progression in low-to-high base payout order.

        Each connection emits the standard updateGlobalMult event supported by
        the pinned Web SDK. The frontend must override its default retrigger
        reset for Super Free Spins, whose progression persists by approved rule.
        """
        ordered = sorted(wins, key=self.connection_order_key)
        for win in ordered:
            base_win = (
                float(win.get("meta", {}).get("winWithoutMult", 0))
                * float(win.get("meta", {}).get("clusterMult", 1))
            )
            # Natural/Regular Bonus starts at 1x and pays the first
            # connection. Super Free Spins starts at 2x.
            applied_multiplier = self.bonus_multiplier
            win["meta"]["globalMult"] = applied_multiplier
            win["win"] = base_win * applied_multiplier
            self.global_multiplier = applied_multiplier
            update_global_mult_event(self)
            self.bonus_connection_count += 1
            self.bonus_multiplier = min(max(2, applied_multiplier * 2), 512)

    def check_fs_condition(self, scatter_key: str = "scatter") -> bool:
        """Natural trigger threshold uses unique Scatters seen in this spin."""
        unique_scatters = self.count_unique_scatter_symbols()
        if self.gametype == self.config.basegame_type:
            return unique_scatters >= 4
        return unique_scatters >= 3 and self.bonus_retriggers < 3

    def check_freespin_entry(self, scatter_key: str = "scatter") -> bool:
        """Honor SDK forced-freegame distributions with cascade-wide Scatter count."""
        return self.count_unique_scatter_symbols() >= 4

    def emit_scatter_feature_event(self, *, basegame_trigger: bool, freegame_trigger: bool) -> None:
        """Emit padded Scatter positions without mutating SDK board metadata."""
        had_special_symbols = hasattr(self, "special_syms_on_board")
        if not had_special_symbols:
            self.special_syms_on_board = {}
        original_scatter_map = self.special_syms_on_board
        original_positions = original_scatter_map.get("scatter", [])
        self.special_syms_on_board = dict(original_scatter_map)
        self.special_syms_on_board["scatter"] = [dict(position) for position in original_positions]
        try:
            fs_trigger_event(
                self,
                basegame_trigger=basegame_trigger,
                freegame_trigger=freegame_trigger,
            )
        finally:
            if had_special_symbols:
                self.special_syms_on_board = original_scatter_map
                self.special_syms_on_board["scatter"] = original_positions
            else:
                del self.special_syms_on_board

    def update_freespin_amount(self, scatter_key: str = "scatter") -> None:
        """Award exactly ten spins for a natural trigger or forced Bonus Buy."""
        if self.count_unique_scatter_symbols() < 4:
            raise RuntimeError("Natural Bonus requires four unique Scatters in the full cascade chain")
        self.tot_fs = 10
        self.emit_scatter_feature_event(basegame_trigger=True, freegame_trigger=False)

    def update_fs_retrigger_amt(self, scatter_key: str = "scatter") -> None:
        """Award +5 after the spin cascade; triggering Scatters stay on board."""
        count = self.count_unique_scatter_symbols()
        if count < 3 or self.bonus_retriggers >= 3:
            return
        self.tot_fs += 5
        self.bonus_spins_awarded += 5
        self.bonus_retriggers += 1
        self.emit_scatter_feature_event(basegame_trigger=False, freegame_trigger=True)
