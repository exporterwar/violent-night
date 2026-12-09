"""Round and feature settlement primitives for VIOLENT NIGHT.

Settlement applies the active multiplier to raw cascade wins and enforces the
round-level max-win cap. Feature purchase prices are deliberately not defined
here: only Bonus Buy's 100x cost is locked; Super Spin prices remain open.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .rules import DEFAULT_RULES, Rules


class PaidMode(str, Enum):
    BASE = "base"
    BONUS_BUY = "bonus_buy"
    SUPER_SPIN_1 = "super_spin_1"
    SUPER_SPIN_2 = "super_spin_2"


@dataclass(frozen=True, slots=True)
class Settlement:
    mode: PaidMode
    wager_x: float
    raw_win_x: float
    applied_multiplier: float
    awarded_win_x: float
    capped: bool


def mode_wager(mode: PaidMode, rules: Rules = DEFAULT_RULES,
               super_spin_1_cost_x: float | None = None,
               super_spin_2_cost_x: float | None = None) -> float:
    """Return paid-mode cost; unknown Super Spin prices fail closed."""
    if mode is PaidMode.BASE:
        return 1.0
    if mode is PaidMode.BONUS_BUY:
        return float(rules.bonus_buy_cost_x)
    if mode is PaidMode.SUPER_SPIN_1:
        if super_spin_1_cost_x is None:
            raise ValueError("Super Spin 1 purchase price is not approved")
        return _positive_cost(super_spin_1_cost_x)
    if mode is PaidMode.SUPER_SPIN_2:
        if super_spin_2_cost_x is None:
            raise ValueError("Super Spin 2 purchase price is not approved")
        return _positive_cost(super_spin_2_cost_x)
    raise ValueError(f"unsupported paid mode: {mode}")


def _positive_cost(value: float) -> float:
    if value <= 0:
        raise ValueError("mode purchase price must be positive")
    return float(value)


def settle_win(
    mode: PaidMode,
    raw_win_x: float,
    wager_x: float,
    multiplier: float = 1.0,
    previous_round_win_x: float = 0.0,
    rules: Rules = DEFAULT_RULES,
) -> Settlement:
    """Apply multiplier and cumulative round cap; all amounts are base-bet x."""
    if min(raw_win_x, previous_round_win_x) < 0 or wager_x <= 0 or multiplier < 0:
        raise ValueError("wins must be nonnegative; wager positive; multiplier nonnegative")
    uncapped = raw_win_x * multiplier
    remaining = max(0.0, float(rules.max_win_x) - previous_round_win_x)
    awarded = min(uncapped, remaining)
    return Settlement(
        mode=mode,
        wager_x=float(wager_x),
        raw_win_x=float(raw_win_x),
        applied_multiplier=float(multiplier),
        awarded_win_x=awarded,
        capped=awarded < uncapped,
    )
