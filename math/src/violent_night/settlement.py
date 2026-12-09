"""Paid-mode accounting and cumulative win-cap settlement for VIOLENT NIGHT."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .rules import DEFAULT_RULES, Rules


class PaidMode(str, Enum):
    BASE = "base"
    BONUS_BUY = "bonus_buy"
    SUPER_FREE_SPINS = "super_free_spins"
    BONUS_CHASER = "bonus_chaser"
    # Legacy modes retained until the owner confirms whether they remain in V1.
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


def mode_wager(
    mode: PaidMode,
    rules: Rules = DEFAULT_RULES,
    super_spin_1_cost_x: float | None = None,
    super_spin_2_cost_x: float | None = None,
) -> float:
    """Return the paid-mode debit in base-bet units."""
    costs = {
        PaidMode.BASE: 1.0,
        PaidMode.BONUS_BUY: float(rules.bonus_buy_cost_x),
        PaidMode.SUPER_FREE_SPINS: float(rules.super_free_spins_cost_x),
        PaidMode.BONUS_CHASER: float(rules.bonus_chaser_cost_x),
        PaidMode.SUPER_SPIN_1: float(rules.super_spin_1_cost_x if super_spin_1_cost_x is None else super_spin_1_cost_x),
        PaidMode.SUPER_SPIN_2: float(rules.super_spin_2_cost_x if super_spin_2_cost_x is None else super_spin_2_cost_x),
    }
    cost = costs.get(mode)
    if cost is None or cost <= 0:
        raise ValueError(f"unsupported or invalid paid mode: {mode}")
    return cost


def settle_win(
    mode: PaidMode,
    raw_win_x: float,
    wager_x: float,
    multiplier: float = 1.0,
    previous_round_win_x: float = 0.0,
    rules: Rules = DEFAULT_RULES,
) -> Settlement:
    """Apply multiplier and the overall 50,000× base-bet round cap."""
    if min(raw_win_x, previous_round_win_x) < 0 or wager_x <= 0 or multiplier < 0:
        raise ValueError("wins must be nonnegative; wager positive; multiplier nonnegative")
    uncapped = raw_win_x * multiplier
    remaining = max(0.0, float(rules.max_win_x) - previous_round_win_x)
    awarded = min(uncapped, remaining)
    return Settlement(
        mode=mode, wager_x=float(wager_x), raw_win_x=float(raw_win_x),
        applied_multiplier=float(multiplier), awarded_win_x=awarded,
        capped=awarded < uncapped,
    )
