"""VIOLENT NIGHT SDK executable hooks."""
from game_calculations import GameCalculations


class GameExecutables(GameCalculations):
    """Feature-state hooks. These mechanics remain provisional pending rule sign-off."""

    def reset_violent_night_feature_state(self):
        self.bonus_multiplier = 2
        self.chasers_collected = 0

    def reset_book(self):
        super().reset_book()
        self.reset_violent_night_feature_state()

    def update_violent_night_bonus_multiplier(self):
        if self.win_data.get("totalWin", 0) > 0:
            self.bonus_multiplier += 1
            self.bonus_multiplier = min(self.bonus_multiplier, 512)
