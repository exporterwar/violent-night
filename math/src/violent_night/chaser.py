"""Owner-approved Bonus Chaser state and payout settlement.

This is a deterministic diagnostic model only. It does not make Chaser a
Stake Engine static-book mode or implement the player's RGS stop command.
"""
from __future__ import annotations

from dataclasses import dataclass

from .cascade import CascadeResult


CHASER_PAYOUT_CAP_X = 10_000
CHASER_PURCHASE_COST_X = 4
CHASER_MULTIPLIER_CAP = 512


@dataclass(frozen=True, slots=True)
class ChaserState:
    active: bool = True
    multiplier: int = 1
    connection_count: int = 0
    paid_win_x: float = 0.0


def start_chaser() -> ChaserState:
    """A new 4x purchase starts a fresh, active 1x progression."""
    return ChaserState()


def settle_chaser_connections(
    cascades: CascadeResult,
    state: ChaserState,
) -> tuple[float, ChaserState]:
    """Settle all connections in this completed cascade chain, then apply cap.

    A no-win chain leaves Chaser active. Within each board evaluation,
    connections settle from lowest base payout to highest. The first
    connection activates at 1x without paying; the next pays at 2x.
    """
    if not state.active:
        raise ValueError("cannot settle connections for an inactive Chaser")

    multiplier = state.multiplier
    connection_count = state.connection_count
    paid_total = 0.0
    cumulative = state.paid_win_x

    for step in cascades.steps:
        for win in sorted(step.wins, key=lambda item: (item.payout_x, item.symbol_id)):
            connection_count += 1
            if connection_count == 1:
                multiplier = 2
                continue

            remaining = max(0.0, CHASER_PAYOUT_CAP_X - cumulative - paid_total)
            awarded = min(float(win.payout_x) * multiplier, remaining)
            paid_total += awarded
            if awarded < float(win.payout_x) * multiplier:
                next_state = ChaserState(False, multiplier, connection_count, cumulative + paid_total)
                return paid_total, next_state

            multiplier = min(multiplier * 2, CHASER_MULTIPLIER_CAP)
            if cumulative + paid_total >= CHASER_PAYOUT_CAP_X:
                return paid_total, ChaserState(False, multiplier, connection_count, cumulative + paid_total)

    return paid_total, ChaserState(True, multiplier, connection_count, cumulative + paid_total)


def disable_chaser_after_settlement(state: ChaserState) -> ChaserState:
    """Apply a player stop only after the current cascade payout is settled."""
    if not state.active:
        return state
    return ChaserState(False, state.multiplier, state.connection_count, state.paid_win_x)


def interrupt_chaser_for_natural_bonus(state: ChaserState) -> ChaserState:
    """Natural Bonus takes priority and discards the Chaser progression."""
    return ChaserState(active=False, multiplier=1, connection_count=0, paid_win_x=0.0)
