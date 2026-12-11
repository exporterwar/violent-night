"""Owner-approved VIOLENT NIGHT V1 rules.

The symbol inventory and gameplay structure are approved. Numeric paytable
tiers and reel-stop distributions are not approved, so defaults are deliberately
uncalibrated and fail closed when a paying cluster is evaluated.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class SymbolKind(str, Enum):
    PAY = "pay"
    SCATTER = "scatter"


@dataclass(frozen=True, slots=True)
class Symbol:
    id: str
    kind: SymbolKind
    weight: int | None = None


@dataclass(frozen=True, slots=True)
class Rules:
    version: str
    rows: int
    columns: int
    minimum_cluster: int
    cascade_limit: int | None
    max_win_x: int
    target_rtp: float
    bonus_entry_multiplier: int
    bonus_buy_cost_x: int
    super_free_spins_cost_x: int
    bonus_spins: int
    bonus_multiplier_cap: int
    symbols: tuple[Symbol, ...]
    paytable: tuple[tuple[str, tuple[tuple[int, float], ...]], ...]
    calibration_approved: bool = False

    def validate(self) -> None:
        locked = (
            self.rows, self.columns, self.minimum_cluster, self.max_win_x,
            self.target_rtp, self.bonus_entry_multiplier, self.bonus_buy_cost_x,
            self.super_free_spins_cost_x, self.bonus_spins, self.bonus_multiplier_cap,
        )
        if locked != (7, 7, 5, 50_000, 0.965, 1, 50, 100, 10, 512):
            raise ValueError("An owner-approved VIOLENT NIGHT V1 parameter changed")
        if self.cascade_limit is not None and self.cascade_limit < 1:
            raise ValueError("cascade_limit must be positive or None for unlimited")
        ids = [symbol.id for symbol in self.symbols]
        if len(ids) != len(set(ids)):
            raise ValueError("Symbol ids must be unique")
        if any(symbol.weight is not None and symbol.weight <= 0 for symbol in self.symbols):
            raise ValueError("Configured symbol weights must be positive or unset")
        expected = {
            "A": SymbolKind.PAY, "K": SymbolKind.PAY, "Q": SymbolKind.PAY,
            "J": SymbolKind.PAY, "MASK": SymbolKind.PAY, "RAVEN": SymbolKind.PAY,
            "SKULL": SymbolKind.PAY, "SCATTER": SymbolKind.SCATTER,
        }
        actual = {symbol.id: symbol.kind for symbol in self.symbols}
        if actual != expected:
            raise ValueError(
                "V1 must contain exactly seven paying symbols and one non-paying Scatter; no Wild"
            )
        if not isinstance(self.calibration_approved, bool):
            raise ValueError("calibration_approved must be a boolean")
        paytable_symbols = [symbol_id for symbol_id, _ in self.paytable]
        if len(paytable_symbols) != len(set(paytable_symbols)):
            raise ValueError("Paytable symbol entries must be unique")
        for symbol_id, tiers in self.paytable:
            if symbol_id not in ids or actual[symbol_id] is not SymbolKind.PAY or not tiers:
                raise ValueError("Paytable may contain only paying symbols with nonempty tiers")
            if tuple(sorted(tiers)) != tiers:
                raise ValueError("Paytable tiers must be ascending")
            if any(size < self.minimum_cluster or amount < 0 for size, amount in tiers):
                raise ValueError("Invalid paytable tier")
            if any(
                round(amount * 100) % 10 != 0
                or abs(amount * 100 - round(amount * 100)) > 1e-8
                for _, amount in tiers
            ):
                raise ValueError("Stake SDK/RGS payouts must use 0.10x increments in hundredths")
        if self.calibration_approved and set(paytable_symbols) != {
            symbol.id for symbol in self.symbols if symbol.kind is SymbolKind.PAY
        }:
            raise ValueError("approved calibration requires numeric tiers for all seven paying symbols")


# No V1 numeric paytable or symbol weights are approved yet.
DEFAULT_RULES = Rules(
    version="v1-owner-approved-2026-12-11-uncalibrated",
    rows=7, columns=7, minimum_cluster=5, cascade_limit=None,
    max_win_x=50_000, target_rtp=0.965,
    bonus_entry_multiplier=1, bonus_buy_cost_x=50,
    super_free_spins_cost_x=100, bonus_spins=10,
    bonus_multiplier_cap=512,
    symbols=(
        Symbol("A", SymbolKind.PAY), Symbol("K", SymbolKind.PAY),
        Symbol("Q", SymbolKind.PAY), Symbol("J", SymbolKind.PAY),
        Symbol("MASK", SymbolKind.PAY), Symbol("RAVEN", SymbolKind.PAY),
        Symbol("SKULL", SymbolKind.PAY), Symbol("SCATTER", SymbolKind.SCATTER),
    ),
    paytable=(),
)
DEFAULT_RULES.validate()


def payout_for(symbol_id: str, cluster_size: int, rules: Rules = DEFAULT_RULES) -> float:
    if cluster_size < rules.minimum_cluster:
        return 0.0
    symbols = {symbol.id: symbol for symbol in rules.symbols}
    symbol = symbols.get(symbol_id)
    if symbol is None:
        raise ValueError(f"Unknown symbol: {symbol_id}")
    if symbol.kind is not SymbolKind.PAY:
        return 0.0
    tiers = dict(rules.paytable).get(symbol_id, ())
    if not tiers:
        raise RuntimeError(
            f"{symbol_id} has no owner-approved numeric paytable; refusing to simulate this winning cluster"
        )
    eligible = [amount for size, amount in tiers if size <= cluster_size]
    return eligible[-1] if eligible else 0.0
