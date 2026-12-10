"""Seeded random generation for VIOLENT NIGHT diagnostics.

Paid-mode simulations use the canonical Stake Math SDK reel strips and mirror
its independent reel stops plus strip-backed tumble refills. The weighted
symbol-bag helpers remain available for isolated unit tests only.
"""
from __future__ import annotations

import csv
import random
from collections.abc import Callable, Sequence
from pathlib import Path

from .grid import Grid
from .rules import DEFAULT_RULES, Rules


SDK_SYMBOL_MAP = {"W": "WILD", "S": "SCATTER"}


def make_symbol_drawer(
    rng: random.Random, rules: Rules = DEFAULT_RULES
) -> Callable[[], str]:
    """Return the legacy iid weighted sampler; not used for paid-mode RTP runs."""
    symbols = tuple(symbol.id for symbol in rules.symbols)
    weights = tuple(symbol.weight for symbol in rules.symbols)
    if not symbols or any(weight <= 0 for weight in weights):
        raise ValueError("symbol weights must be positive")
    return lambda: rng.choices(symbols, weights=weights, k=1)[0]


def generate_grid(
    rng: random.Random, rules: Rules = DEFAULT_RULES
) -> Grid[str]:
    """Generate an iid weighted board for isolated tests, not RTP diagnostics."""
    draw = make_symbol_drawer(rng, rules)
    return Grid([
        [draw() for _ in range(rules.columns)]
        for _ in range(rules.rows)
    ])


def load_repository_reel_strips(
    reel_set: str,
    rules: Rules = DEFAULT_RULES,
) -> tuple[tuple[str, ...], ...]:
    """Load canonical BR0/FR0 strips from the Stake upload candidate."""
    if reel_set not in {"BR0", "FR0"}:
        raise ValueError(f"unsupported V1 reel set: {reel_set}")
    repository_root = Path(__file__).resolve().parents[3]
    csv_path = (
        repository_root
        / "stake-upload"
        / "math-sdk"
        / "games"
        / "violent_night"
        / "reels"
        / f"{reel_set}.csv"
    )
    if not csv_path.is_file():
        raise FileNotFoundError(
            f"Canonical {reel_set} reel strip not found at {csv_path}; "
            "run simulations from a complete repository checkout."
        )

    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))

    if not rows or any(len(row) != rules.columns for row in rows):
        raise ValueError(
            f"{reel_set} must contain {rules.columns} columns and at least one row"
        )
    strips = tuple(
        tuple(SDK_SYMBOL_MAP.get(row[column].strip(), row[column].strip()) for row in rows)
        for column in range(rules.columns)
    )
    known = {symbol.id for symbol in rules.symbols}
    unknown = {symbol for strip in strips for symbol in strip} - known
    if unknown:
        raise ValueError(f"{reel_set} contains unknown symbols: {sorted(unknown)}")
    if any(len(strip) < rules.rows for strip in strips):
        raise ValueError(f"every {reel_set} reel must be at least {rules.rows} symbols long")
    return strips


class ReelStripSampler:
    """Mirror SDK reel stops and its top-padding-aware tumble refill order."""

    def __init__(
        self,
        rng: random.Random,
        reel_strips: Sequence[Sequence[str]],
        rules: Rules = DEFAULT_RULES,
        include_padding: bool = True,
    ) -> None:
        if len(reel_strips) != rules.columns:
            raise ValueError(f"expected {rules.columns} reel strips")
        if any(len(strip) < rules.rows for strip in reel_strips):
            raise ValueError("each reel strip must be at least one board high")
        self.rng = rng
        self.reel_strips = tuple(tuple(strip) for strip in reel_strips)
        self.rules = rules
        self.include_padding = include_padding
        self.reel_positions: list[int] = []
        self.top_symbols: list[str] = []

    @classmethod
    def from_repository(
        cls,
        rng: random.Random,
        reel_set: str,
        rules: Rules = DEFAULT_RULES,
    ) -> "ReelStripSampler":
        return cls(rng, load_repository_reel_strips(reel_set, rules), rules)

    def draw_grid(self) -> Grid[str]:
        """Choose one independent stop per reel and reveal consecutive symbols."""
        columns: list[list[str]] = []
        self.reel_positions = []
        self.top_symbols = []
        for strip in self.reel_strips:
            stop = self.rng.randrange(len(strip))
            self.reel_positions.append(stop)
            self.top_symbols.append(strip[(stop - 1) % len(strip)])
            columns.append([
                strip[(stop + row) % len(strip)]
                for row in range(self.rules.rows)
            ])
        return Grid([
            [columns[column][row] for column in range(self.rules.columns)]
            for row in range(self.rules.rows)
        ])

    def refill_symbols_for_column(self, column: int, count: int) -> list[str]:
        """Return new symbols in final top-to-bottom board order.

        The SDK consumes the old top-padding symbol first, then walks backward
        through the reel strip for each additional removed symbol. It prepends
        each new symbol, so the resulting board order is the reverse of draw
        order. The next top-padding symbol is updated after the tumble.
        """
        if not self.reel_positions or not self.top_symbols:
            raise RuntimeError("draw_grid() must be called before tumble refills")
        if not 0 <= column < self.rules.columns or count < 0:
            raise ValueError("invalid reel column or refill count")
        if count == 0:
            return []

        strip = self.reel_strips[column]
        draw_order: list[str] = []
        for index in range(count):
            position = (self.reel_positions[column] - 1) % len(strip)
            self.reel_positions[column] = position
            if index == 0 and self.include_padding:
                symbol = self.top_symbols[column]
            else:
                symbol = strip[position]
            draw_order.append(symbol)

        if self.include_padding:
            self.top_symbols[column] = strip[
                (self.reel_positions[column] - 1) % len(strip)
            ]
        return list(reversed(draw_order))
