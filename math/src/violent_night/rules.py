"""Configurable VIOLENT NIGHT V1 math rules.

Provisional defaults are engineering assumptions, not balanced game math.
Locked product parameters are validated and cannot drift accidentally.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum


class SymbolKind(str, Enum):
    PAY = "pay"
    WILD = "wild"
    SCATTER = "scatter"
    CHASER = "chaser"


@dataclass(frozen=True, slots=True)
class Symbol:
    id: str
    kind: SymbolKind
    weight: int


@dataclass(frozen=True, slots=True)
class Rules:
    version: str
    rows: int
    columns: int
    minimum_cluster: int
    cascade_limit: int
    max_win_x: int
    target_rtp: float
    bonus_entry_multiplier: int
    bonus_buy_cost_x: int
    bonus_spins: int
    super_spin_1_multiplier: int
    super_spin_2_multiplier: int
    super_spin_1_cost_x: int
    super_spin_2_cost_x: int
    super_spin_multiplier_cap: int
    symbols: tuple[Symbol, ...]
    paytable: tuple[tuple[str, tuple[tuple[int, float], ...]], ...]

    def validate(self) -> None:
        locked = (self.rows, self.columns, self.max_win_x, self.target_rtp,
                  self.bonus_entry_multiplier, self.bonus_buy_cost_x,
                  self.super_spin_1_multiplier, self.super_spin_2_multiplier,
                  self.super_spin_1_cost_x, self.super_spin_2_cost_x,
                  self.super_spin_multiplier_cap)
        if locked != (7, 7, 50_000, 0.965, 2, 100, 32, 128, 250, 1000, 512):
            raise ValueError("A locked VIOLENT NIGHT product parameter changed")
        if self.minimum_cluster < 2 or self.cascade_limit < 1:
            raise ValueError("Invalid cluster or cascade limit")
        ids = [s.id for s in self.symbols]
        if len(ids) != len(set(ids)) or any(s.weight <= 0 for s in self.symbols):
            raise ValueError("Symbol ids must be unique and weights positive")
        kinds = {s.kind for s in self.symbols}
        if not {SymbolKind.PAY, SymbolKind.WILD, SymbolKind.SCATTER}.issubset(kinds):
            raise ValueError("Pay, Wild and Scatter symbols are required")
        for symbol_id, tiers in self.paytable:
            if symbol_id not in ids or not tiers:
                raise ValueError("Invalid paytable symbol or empty tiers")
            if tuple(sorted(tiers)) != tiers:
                raise ValueError("Paytable tiers must be ascending")
            if any(size < self.minimum_cluster or amount < 0 for size, amount in tiers):
                raise ValueError("Invalid paytable tier")


# V1 defaults below unblock implementation. They are NOT calibrated.
DEFAULT_RULES = Rules(
    version="v1-provisional-0.1",
    rows=7, columns=7, minimum_cluster=5, cascade_limit=20,
    max_win_x=50_000, target_rtp=0.965,
    bonus_entry_multiplier=2, bonus_buy_cost_x=100, bonus_spins=10,
    super_spin_1_multiplier=32, super_spin_2_multiplier=128,
    super_spin_1_cost_x=250, super_spin_2_cost_x=1000,
    super_spin_multiplier_cap=512,
    symbols=(
        Symbol("A", SymbolKind.PAY, 10), Symbol("K", SymbolKind.PAY, 12),
        Symbol("Q", SymbolKind.PAY, 14), Symbol("J", SymbolKind.PAY, 16),
        Symbol("MASK", SymbolKind.PAY, 18), Symbol("RAVEN", SymbolKind.PAY, 20),
        Symbol("WILD", SymbolKind.WILD, 3), Symbol("SCATTER", SymbolKind.SCATTER, 2),
        Symbol("CHASER", SymbolKind.CHASER, 2),
    ),
    paytable=(
        ("A", ((5,.20),(6,.30),(7,.45),(8,.65),(9,.90),(10,1.20),(12,1.80),(15,2.80),(20,5),(25,8),(30,12),(35,18),(40,28),(49,50))),
        ("K", ((5,.25),(6,.35),(7,.55),(8,.75),(9,1),(10,1.4),(12,2.1),(15,3.2),(20,6),(25,9.5),(30,15),(35,22),(40,34),(49,60))),
        ("Q", ((5,.30),(6,.45),(7,.65),(8,.90),(9,1.2),(10,1.6),(12,2.4),(15,3.8),(20,7),(25,11),(30,17),(35,26),(40,40),(49,75))),
        ("J", ((5,.35),(6,.50),(7,.75),(8,1),(9,1.4),(10,1.9),(12,2.8),(15,4.4),(20,8),(25,13),(30,20),(35,30),(40,48),(49,90))),
        ("MASK", ((5,.45),(6,.65),(7,.95),(8,1.3),(9,1.8),(10,2.4),(12,3.6),(15,5.5),(20,10),(25,16),(30,25),(35,38),(40,60),(49,120))),
        ("RAVEN", ((5,.60),(6,.85),(7,1.2),(8,1.7),(9,2.3),(10,3),(12,4.5),(15,7),(20,13),(25,21),(30,32),(35,50),(40,80),(49,160))),
    ),
)
DEFAULT_RULES.validate()


def payout_for(symbol_id: str, cluster_size: int, rules: Rules = DEFAULT_RULES) -> float:
    tiers = dict(rules.paytable).get(symbol_id, ())
    eligible = [amount for size, amount in tiers if size <= cluster_size]
    return eligible[-1] if eligible else 0.0
