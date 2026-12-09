"""Entry state for approved VIOLENT NIGHT paid features."""
from __future__ import annotations

from dataclasses import dataclass

from .bonus import BonusConfig, BonusState, DEFAULT_BONUS_CONFIG
from .bonus_features import BonusFeatureState, start_bonus_features
from .rules import DEFAULT_RULES, Rules
from .settlement import PaidMode, mode_wager


@dataclass(frozen=True, slots=True)
class PaidModeEntry:
    mode: PaidMode
    wager_x: float
    bonus: BonusState
    features: BonusFeatureState
    starting_multiplier: int


@dataclass(frozen=True, slots=True)
class ChaserState:
    """Player-controlled Chaser session; no-win does not auto-disable it."""
    active: bool = True
    connection_count: int = 0
    multiplier: int = 1
    winning_payout_x: float = 0.0
    cap_x: int = 10_000


@dataclass(frozen=True, slots=True)
class ChaserConnectionResult:
    state: ChaserState
    payout_x: float
    ended_by_cap: bool


def start_bonus_buy(
    rules: Rules = DEFAULT_RULES,
    bonus_config: BonusConfig = DEFAULT_BONUS_CONFIG,
) -> PaidModeEntry:
    """Regular Bonus Buy: 50× base bet for 10 Free Spins, fresh 1× state."""
    state = BonusState(True, "bonus_buy", rules.bonus_spins, rules.bonus_spins, 0)
    features = start_bonus_features("bonus_buy")
    return PaidModeEntry(
        PaidMode.BONUS_BUY, mode_wager(PaidMode.BONUS_BUY, rules),
        state, features, features.multiplier,
    )


def start_super_free_spins(
    rules: Rules = DEFAULT_RULES,
) -> PaidModeEntry:
    """Super Free Spins: 100× base bet, 10 Free Spins, starts at 2×."""
    state = BonusState(
        True, "super_free_spins", rules.bonus_spins, rules.bonus_spins, 0
    )
    features = start_bonus_features("super_free_spins")
    return PaidModeEntry(
        PaidMode.SUPER_FREE_SPINS,
        mode_wager(PaidMode.SUPER_FREE_SPINS, rules),
        state, features, features.multiplier,
    )


def start_chaser(rules: Rules = DEFAULT_RULES) -> ChaserState:
    """Purchase Chaser on a fresh board; each purchase resets its progression."""
    return ChaserState(active=True, cap_x=10_000)


def settle_chaser_connections(
    state: ChaserState,
    connection_payouts_x: tuple[float, ...],
) -> ChaserConnectionResult:
    """Settle sorted winning connections; first activates, second pays 2×.

    Call only with winning connection payouts from a completed cascade chain.
    No-win does not end the feature. The player-controlled disable transition
    is handled separately by the caller after the current cascade is settled.
    """
    if not state.active:
        raise ValueError("Chaser is not active")
    if any(value < 0 for value in connection_payouts_x):
        raise ValueError("connection payouts cannot be negative")

    multiplier = state.multiplier
    count = state.connection_count
    total = state.winning_payout_x
    newly_awarded = 0.0
    for base_payout in sorted(connection_payouts_x):
        count += 1
        if count == 1:
            multiplier = 2
            continue
        remaining = max(0.0, state.cap_x - total)
        payout = min(base_payout * multiplier, remaining)
        newly_awarded += payout
        total += payout
        if total >= state.cap_x:
            return ChaserConnectionResult(
                ChaserState(False, count, min(multiplier * 2, 512), total, state.cap_x),
                newly_awarded, True,
            )
        multiplier = min(multiplier * 2, 512)

    return ChaserConnectionResult(
        ChaserState(True, count, multiplier, total, state.cap_x),
        newly_awarded, False,
    )


def disable_chaser_after_settlement(state: ChaserState) -> ChaserState:
    """Disable only after the current cascade and payout have been settled."""
    return ChaserState(
        active=False,
        connection_count=state.connection_count,
        multiplier=state.multiplier,
        winning_payout_x=state.winning_payout_x,
        cap_x=state.cap_x,
    )


# Legacy Super Spin helpers are retained for the separate historical modes.
def start_super_spin(
    mode: PaidMode,
    super_spin_1_cost_x: float | None = None,
    super_spin_2_cost_x: float | None = None,
    rules: Rules = DEFAULT_RULES,
) -> PaidModeEntry:
    if mode not in (PaidMode.SUPER_SPIN_1, PaidMode.SUPER_SPIN_2):
        raise ValueError("mode must be SUPER_SPIN_1 or SUPER_SPIN_2")
    wager = mode_wager(mode, rules, super_spin_1_cost_x, super_spin_2_cost_x)
    multiplier = rules.super_spin_1_multiplier if mode is PaidMode.SUPER_SPIN_1 else rules.super_spin_2_multiplier
    return PaidModeEntry(mode, wager, BonusState(), BonusFeatureState(multiplier, 0, "super_free_spins"), multiplier)


def advance_super_spin_multiplier(current_multiplier: int, won_connection: bool, rules: Rules = DEFAULT_RULES) -> int:
    if current_multiplier < 1:
        raise ValueError("current multiplier must be positive")
    return min(current_multiplier * 2, rules.super_spin_multiplier_cap) if won_connection else current_multiplier


def should_continue_super_spin(won_connection: bool, cumulative_win_x: float, rules: Rules = DEFAULT_RULES) -> bool:
    if cumulative_win_x < 0:
        raise ValueError("cumulative win cannot be negative")
    return won_connection and cumulative_win_x < rules.max_win_x
