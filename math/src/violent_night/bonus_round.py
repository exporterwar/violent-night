"""One completed Free Spin, including cascade settlement and retrigger processing."""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import (
    BonusConfig, BonusState, DEFAULT_BONUS_CONFIG,
    apply_retrigger, consume_bonus_spin,
)
from .bonus_features import (
    BonusFeatureConfig, BonusFeatureState, DEFAULT_BONUS_FEATURE_CONFIG,
    reset_after_retrigger, settle_bonus_connections,
)
from .cascade import CascadeResult
from .rules import DEFAULT_RULES, Rules
from .settlement import PaidMode, Settlement, settle_win


@dataclass(frozen=True, slots=True)
class BonusRoundResult:
    bonus: BonusState
    features: BonusFeatureState
    settlement: Settlement
    scatter_count: int
    multiplier_used: int


def settle_bonus_spin(
    bonus: BonusState,
    features: BonusFeatureState,
    cascades: CascadeResult,
    wager_x: float,
    previous_round_win_x: float = 0.0,
    paid_mode: PaidMode = PaidMode.BASE,
    rules: Rules = DEFAULT_RULES,
    bonus_config: BonusConfig = DEFAULT_BONUS_CONFIG,
    feature_config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG,
    pre_settled: tuple[float, BonusFeatureState] | None = None,
) -> BonusRoundResult:
    """Settle the full Free Spin before consuming it.

    Scatter count is the unique count accumulated from the initial board and
    every refill in this spin. Retrigger processing happens after all cascades.
    The first/next connection multipliers are applied per winning cluster.
    """
    if not bonus.active or bonus.spins_remaining <= 0:
        raise ValueError("cannot settle a bonus spin when no spin is active")

    multiplier_used = features.multiplier
    if pre_settled is None:
        adjusted_win, updated_features = settle_bonus_connections(
            cascades, features, feature_config
        )
    else:
        adjusted_win, updated_features = pre_settled
    settlement = settle_win(
        paid_mode,
        adjusted_win,
        wager_x,
        previous_round_win_x=previous_round_win_x,
        rules=rules,
    )
    scatters = cascades.retrigger_scatter_count
    updated_bonus = apply_retrigger(bonus, scatters, bonus_config)
    did_retrigger = updated_bonus.retriggers > bonus.retriggers
    updated_bonus = consume_bonus_spin(updated_bonus)
    if did_retrigger:
        updated_features = reset_after_retrigger(updated_bonus, updated_features)

    return BonusRoundResult(
        updated_bonus, updated_features, settlement, scatters, multiplier_used
    )
