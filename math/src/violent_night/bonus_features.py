"""Connection-driven multiplier progression for bonus and Chaser features."""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import BonusState
from .cascade import CascadeResult
from .evaluator import Win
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


def connection_order_key(win: Win) -> tuple[int, tuple[int, ...]]:
    """Owner-approved order: base payout, then sorted 0-based row-major cells."""
    return (
        win.payout_hundredths,
        tuple(sorted(
            position.row * DEFAULT_RULES.columns + position.column
            for position in win.positions
        )),
    )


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


@dataclass
class BonusConnectionTracker:
    """Incrementally settle each cascade board before deciding to tumble again."""

    feature: BonusFeatureState
    payout_cap_x: float
    config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG
    total_adjusted_payout_x: float = 0.0

    def settle_step(self, wins: tuple[Win, ...]) -> tuple[float, bool]:
        """Settle all simultaneous connections in approved order.

        Returns the step's adjusted payout and whether the round cap has been
        reached. The caller must stop before drawing/refilling another board
        when the second value is true.
        """
        self.config.validate()
        step_total = 0.0
        ordered = sorted(wins, key=connection_order_key)
        for win in ordered:
            raw_adjusted = win.payout_x * self.feature.multiplier
            remaining = max(0.0, self.payout_cap_x - self.total_adjusted_payout_x - step_total)
            # Match the SDK: settle every simultaneous connection in order,
            # clip the final connection to the remaining round allowance,
            # then stop before another cascade/refill.
            step_total += min(raw_adjusted, remaining)
            self.feature = BonusFeatureState(
                multiplier=min(self.feature.multiplier * 2, self.config.multiplier_cap),
                connection_count=self.feature.connection_count + 1,
                mode=self.feature.mode,
            )
        self.total_adjusted_payout_x += step_total
        return step_total, self.total_adjusted_payout_x >= self.payout_cap_x


def settle_bonus_connections(
    cascades: CascadeResult,
    feature: BonusFeatureState,
    config: BonusFeatureConfig = DEFAULT_BONUS_FEATURE_CONFIG,
) -> tuple[float, BonusFeatureState]:
    """Return multiplier-adjusted payout and the next connection state."""
    tracker = BonusConnectionTracker(feature, float("inf"), config)
    for step in cascades.steps:
        tracker.settle_step(step.wins)
    return tracker.total_adjusted_payout_x, tracker.feature


def reset_after_retrigger(
    bonus: BonusState,
    feature: BonusFeatureState,
) -> BonusFeatureState:
    """Preserve multiplier and connection progression through every retrigger."""
    return feature
