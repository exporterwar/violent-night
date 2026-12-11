"""Seeded random generation for VIOLENT NIGHT diagnostics.

Paid-mode simulations use canonical Stake Math SDK reel strips and mirror
independent reel stops, forced-Scatter feature-entry boards, and strip-backed
tumble refills. The weighted symbol-bag helpers remain test-only.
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
    """Return the legacy iid sampler only when explicit weights are supplied."""
    symbols = tuple(symbol.id for symbol in rules.symbols)
    weights = tuple(symbol.weight for symbol in rules.symbols)
    if not symbols or any(weight is None or weight <= 0 for weight in weights):
        raise ValueError(
            "approved symbol weights are not configured; refusing iid sampling"
        )
    return lambda: rng.choices(symbols, weights=weights, k=1)[0]


def generate_grid(
    rng: random.Random, rules: Rules = DEFAULT_RULES
) -> Grid[str]:
    """Generate an iid weighted board only from explicitly weighted test rules."""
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
        repository_root / "stake-upload" / "math-sdk" / "games"
        / "violent_night" / "reels" / f"{reel_set}.csv"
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
    return validate_reel_strips(strips, rules, reel_set)


def validate_reel_strips(
    reel_strips: Sequence[Sequence[str]],
    rules: Rules = DEFAULT_RULES,
    label: str = "candidate",
) -> tuple[tuple[str, ...], ...]:
    """Require a complete V1 inventory without assuming any numeric counts."""
    if len(reel_strips) != rules.columns:
        raise ValueError(f"{label} must contain exactly {rules.columns} reels")
    strips = tuple(tuple(strip) for strip in reel_strips)
    if any(len(strip) < rules.rows for strip in strips):
        raise ValueError(f"every {label} reel must be at least {rules.rows} symbols long")
    known = {symbol.id for symbol in rules.symbols}
    present = {symbol for strip in strips for symbol in strip}
    unknown = present - known
    if unknown:
        raise ValueError(f"{label} contains unknown symbols: {sorted(unknown)}")
    missing = known - present
    if missing:
        raise ValueError(f"{label} is missing required V1 symbols: {sorted(missing)}")
    return strips


class ReelStripSampler:
    """Mirror SDK reel stops, forced feature entry, and padded tumble refills."""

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

    def _build_grid(self, reel_positions: Sequence[int]) -> Grid[str]:
        columns: list[list[str]] = []
        self.reel_positions = []
        self.top_symbols = []
        for column, strip in enumerate(self.reel_strips):
            stop = reel_positions[column] % len(strip)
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

    def draw_grid(self) -> Grid[str]:
        """Choose one independent stop per reel and reveal consecutive symbols."""
        positions = [
            self.rng.randrange(len(strip))
            for strip in self.reel_strips
        ]
        return self._build_grid(positions)

    def draw_forced_scatter_grid(
        self,
        scatter_count: int,
        scatter_symbol: str = "SCATTER",
    ) -> Grid[str]:
        """Mirror the pinned SDK's force_special_board/force_board_from_reelstrips.

        Select distinct reels weighted by their Scatter-stop density, select a
        Scatter stop on each chosen reel, randomize its visible row, and retry
        until the initial board contains exactly the requested Scatter count.
        """
        if not 1 <= scatter_count <= self.rules.columns:
            raise ValueError("forced Scatter count must be between 1 and reel count")
        scatter_stops = [
            [index for index, symbol in enumerate(strip) if symbol == scatter_symbol]
            for strip in self.reel_strips
        ]
        symbol_probabilities = [
            len(stops) / len(self.reel_strips[column])
            for column, stops in enumerate(scatter_stops)
        ]
        if sum(probability > 0 for probability in symbol_probabilities) < scatter_count:
            raise ValueError("not enough reels contain the requested Scatter symbol")

        while True:
            remaining_probabilities = list(symbol_probabilities)
            forced_stops: dict[int, int] = {}
            while len(forced_stops) != scatter_count:
                possible_reels = [
                    index for index, probability in enumerate(remaining_probabilities)
                    if probability > 0
                ]
                possible_probabilities = [
                    remaining_probabilities[index] for index in possible_reels
                ]
                if not possible_reels:
                    raise RuntimeError("could not select enough distinct Scatter reels")
                chosen_reel = self.rng.choices(
                    possible_reels, weights=possible_probabilities, k=1
                )[0]
                forced_stops[chosen_reel] = self.rng.choice(scatter_stops[chosen_reel])
                remaining_probabilities[chosen_reel] = 0

            positions: list[int | None] = [None] * self.rules.columns
            for reel, stop in forced_stops.items():
                positions[reel] = stop - self.rng.randint(0, self.rules.rows - 1)
            for reel, position in enumerate(positions):
                if position is None:
                    positions[reel] = self.rng.randrange(len(self.reel_strips[reel]))

            grid = self._build_grid([int(position) for position in positions])
            actual_count = sum(
                cell == scatter_symbol
                for row in grid.rows
                for cell in row
            )
            if actual_count == scatter_count:
                return grid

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
