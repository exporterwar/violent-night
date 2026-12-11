"""Entry state for the two approved V1 paid bonus modes."""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import BonusConfig, BonusState, DEFAULT_BONUS_CONFIG
from .bonus_features import BonusFeatureState, start_bonus_features
from .rules import DEFAULT_RULES, Rules
from .settlement import PaidMode, mode_wager


@dataclass(frozen=True, slots=True)
class PaidModeEntry:
    mode: PaidMode
    wager_x: float
    bonus: BonusState
    features: BonusFeatureState
    starting_multiplier: int


def start_bonus_buy(
    rules: Rules = DEFAULT_RULES,
    bonus_config: BonusConfig = DEFAULT_BONUS_CONFIG,
) -> PaidModeEntry:
    """Regular Bonus Buy: 50× base bet for 10 Free Spins, fresh 1× state."""
    state = BonusState(True, "bonus_buy", rules.bonus_spins, rules.bonus_spins, 0)
    features = start_bonus_features("bonus_buy")
    return PaidModeEntry(
        PaidMode.BONUS_BUY, mode_wager(PaidMode.BONUS_BUY, rules),
        state, features, features.multiplier,
    )


def start_super_free_spins(
    rules: Rules = DEFAULT_RULES,
) -> PaidModeEntry:
    """Super Free Spins: 100× base bet, 10 Free Spins, starts at 2×."""
    state = BonusState(
        True, "super_free_spins", rules.bonus_spins, rules.bonus_spins, 0
    )
    features = start_bonus_features("super_free_spins")
    return PaidModeEntry(
        PaidMode.SUPER_FREE_SPINS,
        mode_wager(PaidMode.SUPER_FREE_SPINS, rules),
        state, features, features.multiplier,
    )
