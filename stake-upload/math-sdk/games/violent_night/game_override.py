"""VIOLENT NIGHT SDK override layer."""
from game_executables import GameExecutables


class GameStateOverride(GameExecutables):
    def assign_special_sym_function(self):
        # All special symbols are declarative; no Chaser symbol exists.
        return None

    def check_repeat(self) -> None:
        """Never retry a paid round after its overall max-win cap is reached.

        The pinned SDK's generic repeat check can re-roll a forced-freegame
        distribution when the cap was reached before feature entry. A capped
        outcome is terminal, so preserve the SDK repeat counter/guard while
        bypassing criteria and forced-feature retry checks.
        """
        if self.wincap_triggered:
            self.repeat = False
            self.repeat_count += 1
            self.check_current_repeat_count()
            return
        super().check_repeat()
