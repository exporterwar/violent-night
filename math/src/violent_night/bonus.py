"""Natural bonus and Free Spins state machine for VIOLENT NIGHT."""
from __future__ import annotations

from dataclasses import dataclass

from .grid import Grid


@dataclass(frozen=True, slots=True)
class BonusConfig:
    scatter_symbol: str = "SCATTER"
    bonus_threshold: int = 4
    base_bonus_spins: int = 10
    retrigger_scatter_counts: tuple[int, ...] = (3, 4)
    retrigger_spins: int = 5
    maximum_retriggers: int = 3

    def validate(self) -> None:
        if self.bonus_threshold != 4 or self.base_bonus_spins != 10:
            raise ValueError("V1 Natural Bonus is locked at 4+ Scatters for exactly 10 Free Spins")
        if self.retrigger_scatter_counts != (3, 4):
            raise ValueError("V1 retrigger requires exactly 3 or exactly 4 Scatters")
        if self.retrigger_spins != 5 or self.maximum_retriggers != 3:
            raise ValueError("V1 retrigger is +5 Free Spins, at most 3 times")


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
    grid_or_count: Grid[str] | int, config: BonusConfig = DEFAULT_BONUS_CONFIG
) -> BonusTrigger:
    """Natural trigger uses the unique Scatter count accumulated over the full spin.

    Pass an integer from CascadeResult.unique_scatter_count for cascade-aware
    accounting. Passing a Grid is retained for simple board-only unit tests.
    """
    config.validate()
    count = grid_or_count if isinstance(grid_or_count, int) else count_scatters(grid_or_count, config)
    if count >= config.bonus_threshold:
        return BonusTrigger(True, "natural_bonus", config.base_bonus_spins, count)
    return BonusTrigger(False, None, 0, count)


def enter_bonus(
    trigger: BonusTrigger, config: BonusConfig = DEFAULT_BONUS_CONFIG
) -> BonusState:
    config.validate()
    if not trigger.triggered:
        return BonusState()
    spins = config.base_bonus_spins
    return BonusState(True, trigger.mode, spins, spins, 0)


def apply_retrigger(
    state: BonusState,
    scatter_count: int,
    config: BonusConfig = DEFAULT_BONUS_CONFIG,
) -> BonusState:
    """Award +5 only for exactly 3 or 4 unique Scatters, maximum three retriggers."""
    config.validate()
    if (
        not state.active
        or scatter_count not in config.retrigger_scatter_counts
        or state.retriggers >= config.maximum_retriggers
    ):
        return state
    added = config.retrigger_spins
    return BonusState(
        active=True,
        mode=state.mode,
        spins_remaining=state.spins_remaining + added,
        spins_awarded_total=state.spins_awarded_total + added,
        retriggers=state.retriggers + 1,
    )


def consume_bonus_spin(state: BonusState) -> BonusState:
    """Consume a spin after its cascades and retrigger decision are complete."""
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
