"""Entry models and progression rules for paid VIOLENT NIGHT modes.

Super Spin entry prices, starting multipliers, multiplier progression and
continuation rules are owner-approved. The simulation integrates these rules
with the current provisional 7x7 board generator and cascade resolver; this is
a diagnostic model, not final math certification.
"""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import BonusConfig, BonusState, DEFAULT_BONUS_CONFIG, BonusTrigger, enter_bonus
from .bonus_features import BonusFeatureState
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
    """Purchase the standard bonus directly, without a Scatter check."""
    spins = min(rules.bonus_spins, bonus_config.maximum_spins_awarded)
    trigger = BonusTrigger(True, "bonus_buy", spins, 0)
    state = enter_bonus(trigger, bonus_config)
    return PaidModeEntry(
        PaidMode.BONUS_BUY,
        mode_wager(PaidMode.BONUS_BUY, rules),
        state,
        BonusFeatureState(multiplier=rules.bonus_entry_multiplier),
        rules.bonus_entry_multiplier,
    )


def start_super_spin(
    mode: PaidMode,
    super_spin_1_cost_x: float | None = None,
    super_spin_2_cost_x: float | None = None,
    rules: Rules = DEFAULT_RULES,
) -> PaidModeEntry:
    """Start a Super Spin at its locked multiplier, not its purchase price."""
    if mode not in (PaidMode.SUPER_SPIN_1, PaidMode.SUPER_SPIN_2):
        raise ValueError("mode must be SUPER_SPIN_1 or SUPER_SPIN_2")
    wager = mode_wager(
        mode, rules,
        super_spin_1_cost_x=super_spin_1_cost_x,
        super_spin_2_cost_x=super_spin_2_cost_x,
    )
    multiplier = (
        rules.super_spin_1_multiplier
        if mode is PaidMode.SUPER_SPIN_1
        else rules.super_spin_2_multiplier
    )
    return PaidModeEntry(
        mode, wager, BonusState(), BonusFeatureState(multiplier=multiplier),
        multiplier,
    )



def advance_super_spin_multiplier(current_multiplier: int, won_connection: bool, rules: Rules = DEFAULT_RULES) -> int:
    """Double after a winning connection, capped at 512x; otherwise hold."""
    if current_multiplier < 1:
        raise ValueError("current multiplier must be positive")
    if not won_connection:
        return current_multiplier
    return min(current_multiplier * 2, rules.super_spin_multiplier_cap)


def should_continue_super_spin(won_connection: bool, cumulative_win_x: float, rules: Rules = DEFAULT_RULES) -> bool:
    """Continue only after a winning connection and before the 50,000x round cap."""
    if cumulative_win_x < 0:
        raise ValueError("cumulative win cannot be negative")
    return won_connection and cumulative_win_x < rules.max_win_x
