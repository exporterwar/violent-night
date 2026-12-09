"""Deterministic tumble/cascade resolution for VIOLENT NIGHT.

Randomness is injected by the caller. This keeps the engine reproducible and
allows a seeded RNG in simulations or precomputed-outcome generation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from .evaluator import Win, evaluate_grid
from .grid import Grid, Position
from .rules import DEFAULT_RULES, Rules


@dataclass(frozen=True, slots=True)
class CascadeStep:
    index: int
    wins: tuple[Win, ...]
    removed: tuple[Position, ...]
    grid_after: Grid[str]
    payout_x: float


@dataclass(frozen=True, slots=True)
class CascadeResult:
    initial_grid: Grid[str]
    steps: tuple[CascadeStep, ...]
    total_payout_x: float
    final_grid: Grid[str]
    stopped_by_limit: bool


def tumble(
    grid: Grid[str],
    removed: set[Position],
    draw_symbol: Callable[[], str],
) -> Grid[str]:
    """Remove positions, apply downward gravity, and refill empty cells at top."""
    rows, columns = grid.height, grid.width
    output = [[None for _ in range(columns)] for _ in range(rows)]
    for column in range(columns):
        survivors = [
            grid[Position(row, column)]
            for row in range(rows)
            if Position(row, column) not in removed
        ]
        gap_count = rows - len(survivors)
        new_values = [draw_symbol() for _ in range(gap_count)] + survivors
        for row, value in enumerate(new_values):
            output[row][column] = value
    return Grid(output)


def resolve_cascades(
    grid: Grid[str],
    draw_symbol: Callable[[], str],
    rules: Rules = DEFAULT_RULES,
) -> CascadeResult:
    """Resolve wins until no win remains or the configured cascade limit is hit.

    The initial board is evaluated as cascade 1. The refill callback is called
    only for cells vacated by winning clusters.
    """
    current = grid
    steps: list[CascadeStep] = []
    total = 0.0
    for index in range(1, rules.cascade_limit + 1):
        wins = evaluate_grid(current, rules)
        if not wins:
            break
        removed = {position for win in wins for position in win.positions}
        payout = sum(win.payout_x for win in wins)
        next_grid = tumble(current, removed, draw_symbol)
        steps.append(
            CascadeStep(index, wins, tuple(sorted(removed)), next_grid, payout)
        )
        total += payout
        current = next_grid
    else:
        # The limit is considered hit only if another winning board remains.
        stopped_by_limit = bool(evaluate_grid(current, rules))
        return CascadeResult(grid, tuple(steps), total, current, stopped_by_limit)
    return CascadeResult(grid, tuple(steps), total, current, False)
