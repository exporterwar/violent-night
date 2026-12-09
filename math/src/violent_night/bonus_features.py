"""Connection-driven multiplier progression for bonus and Chaser features."""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import BonusState
from .cascade import CascadeResult
from .rules import DEFAULT_RULES, Rules


@dataclass(frozen=True, slots=True)
class BonusFeatureConfig:
    multiplier_cap: int = 512

    def validate(self) -> None:
        if self.multiplier_cap != 512:
            raise ValueError("V1 bonus multiplier cap is locked at 512x")


@dataclass(frozen=True, slots=True)
class BonusFeatureState:
    multiplier: int = 1
    connection_count: int = 0
    mode: str = "natural_bonus"


DEFAULT_BONUS_FEATURE_CONFIG = BonusFeatureConfig()
DEFAULT_BONUS_FEATURE_CONFIG.validate()


def start_bonus_features(
    mode: str = "natural_bonus",
    config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG,
) -> BonusFeatureState:
    config.validate()
    if mode not in {"natural_bonus", "bonus_buy", "super_free_spins"}:
        raise ValueError(f"unsupported bonus multiplier mode: {mode}")
    return BonusFeatureState(
        multiplier=2 if mode == "super_free_spins" else 1,
        connection_count=0,
        mode=mode,
    )


def settle_bonus_connections(
    cascades: CascadeResult,
    feature: BonusFeatureState,
    config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG,
) -> tuple[float, BonusFeatureState]:
    """Return multiplier-adjusted payout and the next connection state.

    Clusters from each board evaluation are ordered by ascending base payout.
    Natural/regular Bonus Buy: connection 1 activates only; connection 2 pays
    2x; later connections double to 512x. Super Free Spins starts by paying
    connection 1 at 2x and doubles after each winning connection.
    """
    config.validate()
    multiplier = feature.multiplier
    connection_count = feature.connection_count
    total = 0.0

    for step in cascades.steps:
        for win in sorted(step.wins, key=lambda item: (item.payout_x, item.symbol_id)):
            connection_count += 1
            if feature.mode == "super_free_spins":
                total += win.payout_x * multiplier
                multiplier = min(multiplier * 2, config.multiplier_cap)
            elif connection_count == 1:
                # Activation-only connection.
                multiplier = 2
            else:
                total += win.payout_x * multiplier
                multiplier = min(multiplier * 2, config.multiplier_cap)

    return total, BonusFeatureState(multiplier, connection_count, feature.mode)


def reset_after_retrigger(
    bonus: BonusState,
    feature: BonusFeatureState,
) -> BonusFeatureState:
    """Natural and regular Bonus Buy reset; Super Free Spins carries state."""
    if bonus.retriggers <= 0 or feature.mode == "super_free_spins":
        return feature
    return BonusFeatureState(1, 0, feature.mode)
