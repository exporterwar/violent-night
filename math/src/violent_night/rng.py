"""Seeded weighted board generation for reproducible VIOLENT NIGHT simulations."""
from __future__ import annotations

import random
from collections.abc import Callable

from .grid import Grid
from .rules import DEFAULT_RULES, Rules


def make_symbol_drawer(
    rng: random.Random, rules: Rules = DEFAULT_RULES
) -> Callable[[], str]:
    """Return a weighted symbol sampler backed by the supplied seeded RNG."""
    symbols = tuple(symbol.id for symbol in rules.symbols)
    weights = tuple(symbol.weight for symbol in rules.symbols)
    if not symbols or any(weight <= 0 for weight in weights):
        raise ValueError("symbol weights must be positive")
    return lambda: rng.choices(symbols, weights=weights, k=1)[0]


def generate_grid(
    rng: random.Random, rules: Rules = DEFAULT_RULES
) -> Grid[str]:
    """Generate one board in row-major order from the configured symbol bag."""
    draw = make_symbol_drawer(rng, rules)
    return Grid([
        [draw() for _ in range(rules.columns)]
        for _ in range(rules.rows)
    ])
