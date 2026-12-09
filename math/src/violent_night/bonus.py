"""Scatter-triggered bonus state machine.

Trigger thresholds and spin awards are provisional configuration, not approved
commercial rules. This module models state only; it does not draw random boards.
"""
from __future__ import annotations

from dataclasses import dataclass

from .grid import Grid


@dataclass(frozen=True, slots=True)
class BonusConfig:
    scatter_symbol: str = "SCATTER"
    bonus_threshold: int = 4
    super_bonus_threshold: int = 6
    base_bonus_spins: int = 10
    super_bonus_spins: int = 15
    retrigger_threshold: int = 3
    retrigger_spins: int = 5
    maximum_spins_awarded: int = 30

    def validate(self) -> None:
        if self.bonus_threshold < 1:
            raise ValueError("bonus threshold must be positive")
        if self.super_bonus_threshold < self.bonus_threshold:
            raise ValueError("super bonus threshold must be >= bonus threshold")
        if min(self.base_bonus_spins, self.super_bonus_spins,
               self.retrigger_threshold, self.retrigger_spins,
               self.maximum_spins_awarded) < 1:
            raise ValueError("bonus spin settings must be positive")


@dataclass(frozen=True, slots=True)
class BonusTrigger:
    triggered: bool
    mode: str | None
    spins_awarded: int
    scatter_count: int


@dataclass(frozen=True, slots=True)
class BonusState:
    active: bool = False
    mode: str | None = None
    spins_remaining: int = 0
    spins_awarded_total: int = 0
    retriggers: int = 0


DEFAULT_BONUS_CONFIG = BonusConfig()
DEFAULT_BONUS_CONFIG.validate()


def count_scatters(grid: Grid[str], config: BonusConfig = DEFAULT_BONUS_CONFIG) -> int:
    config.validate()
    return sum(cell == config.scatter_symbol for row in grid.rows for cell in row)


def detect_bonus_trigger(
    grid: Grid[str], config: BonusConfig = DEFAULT_BONUS_CONFIG
) -> BonusTrigger:
    count = count_scatters(grid, config)
    if count >= config.super_bonus_threshold:
        return BonusTrigger(True, "super_bonus", config.super_bonus_spins, count)
    if count >= config.bonus_threshold:
        return BonusTrigger(True, "bonus", config.base_bonus_spins, count)
    return BonusTrigger(False, None, 0, count)


def enter_bonus(
    trigger: BonusTrigger, config: BonusConfig = DEFAULT_BONUS_CONFIG
) -> BonusState:
    config.validate()
    if not trigger.triggered:
        return BonusState()
    spins = min(trigger.spins_awarded, config.maximum_spins_awarded)
    return BonusState(True, trigger.mode, spins, spins, 0)


def apply_retrigger(
    state: BonusState,
    scatter_count: int,
    config: BonusConfig = DEFAULT_BONUS_CONFIG,
) -> BonusState:
    """Add retrigger spins while enforcing the configured total-award ceiling."""
    config.validate()
    if not state.active or scatter_count < config.retrigger_threshold:
        return state
    room = max(0, config.maximum_spins_awarded - state.spins_awarded_total)
    added = min(config.retrigger_spins, room)
    return BonusState(
        active=state.active,
        mode=state.mode,
        spins_remaining=state.spins_remaining + added,
        spins_awarded_total=state.spins_awarded_total + added,
        retriggers=state.retriggers + (1 if added else 0),
    )


def consume_bonus_spin(state: BonusState) -> BonusState:
    if not state.active or state.spins_remaining <= 0:
        return state
    remaining = state.spins_remaining - 1
    return BonusState(
        active=remaining > 0,
        mode=state.mode if remaining > 0 else None,
        spins_remaining=remaining,
        spins_awarded_total=state.spins_awarded_total,
        retriggers=state.retriggers,
    )
