"""Provisional Bonus Chaser collection and multiplier progression.

These defaults are implementation assumptions, not approved commercial rules.
The feature state is separate from the base BonusState so the progression can
be simulated and changed without altering scatter-entry mechanics.
"""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import BonusState
from .grid import Grid


@dataclass(frozen=True, slots=True)
class BonusFeatureConfig:
    initial_multiplier: int = 2
    multiplier_increment_per_cascade: int = 1
    chaser_symbol: str = "CHASER"
    chasers_required: int = 5
    chaser_spin_award: int = 3
    maximum_spins_awarded: int = 30

    def validate(self) -> None:
        if self.initial_multiplier < 1:
            raise ValueError("initial multiplier must be positive")
        if self.multiplier_increment_per_cascade < 0:
            raise ValueError("multiplier increment cannot be negative")
        if min(self.chasers_required, self.chaser_spin_award,
               self.maximum_spins_awarded) < 1:
            raise ValueError("Chaser collection settings must be positive")


@dataclass(frozen=True, slots=True)
class BonusFeatureState:
    multiplier: int = 2
    chasers_collected: int = 0


DEFAULT_BONUS_FEATURE_CONFIG = BonusFeatureConfig()
DEFAULT_BONUS_FEATURE_CONFIG.validate()


def start_bonus_features(
    config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG,
) -> BonusFeatureState:
    """Start the feature at the locked 2x bonus-entry multiplier."""
    config.validate()
    return BonusFeatureState(multiplier=config.initial_multiplier)


def count_chasers(grid: Grid[str], config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG) -> int:
    config.validate()
    return sum(cell == config.chaser_symbol for row in grid.rows for cell in row)


def process_bonus_spin(
    bonus: BonusState,
    feature: BonusFeatureState,
    chasers_on_board: int,
    winning_cascades: int,
    config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG,
) -> tuple[BonusState, BonusFeatureState]:
    """Apply one completed bonus spin's Chasers and cascade multiplier growth.

    Chasers are collected once from the completed spin's board. Every full
    collection threshold awards extra spins, subject to the shared total-spin
    award ceiling. Multiplier growth is based on winning cascades in that spin.
    """
    config.validate()
    if chasers_on_board < 0 or winning_cascades < 0:
        raise ValueError("counts cannot be negative")
    if not bonus.active:
        return bonus, feature

    multiplier = feature.multiplier + (
        winning_cascades * config.multiplier_increment_per_cascade
    )
    collected = feature.chasers_collected + chasers_on_board
    awards, remainder = divmod(collected, config.chasers_required)

    room = max(0, config.maximum_spins_awarded - bonus.spins_awarded_total)
    spins_added = min(awards * config.chaser_spin_award, room)
    updated_bonus = BonusState(
        active=bonus.active,
        mode=bonus.mode,
        spins_remaining=bonus.spins_remaining + spins_added,
        spins_awarded_total=bonus.spins_awarded_total + spins_added,
        retriggers=bonus.retriggers + (1 if spins_added else 0),
    )
    return updated_bonus, BonusFeatureState(multiplier, remainder)
