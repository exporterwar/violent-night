"""Owner-approved VIOLENT NIGHT V1 rules.

Gameplay rules are approved; paytable and reel-stop distributions remain
provisional. Numeric symbol weights are deliberately unset until approved.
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
    bonus_chaser_cost_x: int
    bonus_spins: int
    bonus_multiplier_cap: int
    super_spin_1_multiplier: int
    super_spin_2_multiplier: int
    super_spin_1_cost_x: int
    super_spin_2_cost_x: int
    super_spin_multiplier_cap: int
    symbols: tuple[Symbol, ...]
    paytable: tuple[tuple[str, tuple[tuple[int, float], ...]], ...]

    def validate(self) -> None:
        locked = (
            self.rows, self.columns, self.minimum_cluster, self.max_win_x,
            self.target_rtp, self.bonus_entry_multiplier, self.bonus_buy_cost_x,
            self.super_free_spins_cost_x, self.bonus_chaser_cost_x,
            self.bonus_spins, self.bonus_multiplier_cap,
        )
        if locked != (7, 7, 5, 50_000, 0.965, 1, 50, 100, 4, 10, 512):
            raise ValueError("An owner-approved VIOLENT NIGHT parameter changed")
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


# The six existing paying-symbol tables remain provisional baselines.
# SKULL is an approved paying symbol, but its numeric tiers are not approved.
# All reel-stop weights are unset: no production distribution is implied.
DEFAULT_RULES = Rules(
    version="v1-owner-approved-2026-12-11",
    rows=7, columns=7, minimum_cluster=5, cascade_limit=None,
    max_win_x=50_000, target_rtp=0.965,
    bonus_entry_multiplier=1, bonus_buy_cost_x=50,
    super_free_spins_cost_x=100, bonus_chaser_cost_x=4,
    bonus_spins=10, bonus_multiplier_cap=512,
    # Historical Super Spin parameters retained only as legacy diagnostics.
    super_spin_1_multiplier=32, super_spin_2_multiplier=128,
    super_spin_1_cost_x=250, super_spin_2_cost_x=1000,
    super_spin_multiplier_cap=512,
    symbols=(
        Symbol("A", SymbolKind.PAY), Symbol("K", SymbolKind.PAY),
        Symbol("Q", SymbolKind.PAY), Symbol("J", SymbolKind.PAY),
        Symbol("MASK", SymbolKind.PAY), Symbol("RAVEN", SymbolKind.PAY),
        Symbol("SKULL", SymbolKind.PAY), Symbol("SCATTER", SymbolKind.SCATTER),
    ),
    paytable=(
        ("A", ((5,.20),(6,.30),(7,.5),(8,.7),(9,.90),(10,1.20),(12,1.80),(15,2.80),(20,5),(25,8),(30,12),(35,18),(40,28),(49,50))),
        ("K", ((5,.3),(6,.4),(7,.6),(8,.8),(9,1),(10,1.4),(12,2.1),(15,3.2),(20,6),(25,9.5),(30,15),(35,22),(40,34),(49,60))),
        ("Q", ((5,.30),(6,.5),(7,.7),(8,.90),(9,1.2),(10,1.6),(12,2.4),(15,3.8),(20,7),(25,11),(30,17),(35,26),(40,40),(49,75))),
        ("J", ((5,.4),(6,.50),(7,.8),(8,1),(9,1.4),(10,1.9),(12,2.8),(15,4.4),(20,8),(25,13),(30,20),(35,30),(40,48),(49,90))),
        ("MASK", ((5,.5),(6,.7),(7,1.0),(8,1.3),(9,1.8),(10,2.4),(12,3.6),(15,5.5),(20,10),(25,16),(30,25),(35,38),(40,60),(49,120))),
        ("RAVEN", ((5,.60),(6,.9),(7,1.2),(8,1.7),(9,2.3),(10,3),(12,4.5),(15,7),(20,13),(25,21),(30,32),(35,50),(40,80),(49,160))),
    ),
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
            f"{symbol_id} has no approved numeric paytable; refusing to simulate this winning cluster"
        )
    eligible = [amount for size, amount in tiers if size <= cluster_size]
    return eligible[-1] if eligible else 0.0
