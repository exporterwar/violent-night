"""One completed bonus-spin orchestration and cumulative settlement."""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import (
    BonusConfig, BonusState, DEFAULT_BONUS_CONFIG,
    apply_retrigger, consume_bonus_spin,
)
from .bonus_features import (
    BonusFeatureConfig, BonusFeatureState, DEFAULT_BONUS_FEATURE_CONFIG,
    count_chasers, process_bonus_spin,
)
from .cascade import CascadeResult
from .grid import Grid
from .rules import DEFAULT_RULES, Rules
from .settlement import PaidMode, Settlement, settle_win


@dataclass(frozen=True, slots=True)
class BonusRoundResult:
    bonus: BonusState
    features: BonusFeatureState
    settlement: Settlement
    scatter_count: int
    chasers_count: int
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
) -> BonusRoundResult:
    """Settle one completed bonus spin.

    The multiplier at spin start applies uniformly to every cascade payout.
    Winning cascades then grow the persistent multiplier for the NEXT spin.
    Chasers and retrigger Scatters are counted once on the final post-cascade
    board. Feature awards are applied before consuming the just-played spin,
    so a retrigger on the final scheduled spin correctly keeps the bonus alive.
    The max-win cap is cumulative across the entire paid round. Pass the
    originating paid mode (BASE or BONUS_BUY) for correct mode attribution.
    """
    if not bonus.active or bonus.spins_remaining <= 0:
        raise ValueError("cannot settle a bonus spin when no spin is active")
    multiplier_used = features.multiplier
    settlement = settle_win(
        paid_mode,
        cascades.total_payout_x,
        wager_x,
        multiplier=multiplier_used,
        previous_round_win_x=previous_round_win_x,
        rules=rules,
    )
    chasers = count_chasers(cascades.final_grid, feature_config)
    scatters = sum(
        cell == bonus_config.scatter_symbol
        for row in cascades.final_grid.rows for cell in row
    )
    updated_bonus, updated_features = process_bonus_spin(
        bonus, features, chasers, len(cascades.steps), feature_config
    )
    updated_bonus = apply_retrigger(updated_bonus, scatters, bonus_config)
    updated_bonus = consume_bonus_spin(updated_bonus)
    return BonusRoundResult(
        updated_bonus, updated_features, settlement, scatters, chasers,
        multiplier_used,
    )
