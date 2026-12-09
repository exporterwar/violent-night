"""Distinct entry models for Bonus Buy and Super Spin paid modes.

Super Spin prices are owner-approved; gameplay mechanics remain gated pending specification.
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
