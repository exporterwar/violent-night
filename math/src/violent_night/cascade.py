"""Deterministic, unbounded tumble resolution with per-spin Scatter accounting."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Sequence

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
    unique_scatter_count: int = 0


@dataclass(frozen=True, slots=True)
class CascadeResult:
    initial_grid: Grid[str]
    steps: tuple[CascadeStep, ...]
    total_payout_x: float
    final_grid: Grid[str]
    stopped_by_limit: bool
    unique_scatter_count: int = 0
    retrigger_scatter_count: int = 0


def tumble(
    grid: Grid[str],
    removed: set[Position],
    draw_symbol: Callable[[], str] | None = None,
    draw_symbols_for_column: Callable[[int, int], Sequence[str]] | None = None,
) -> Grid[str]:
    """Remove all wins simultaneously, apply gravity, and refill each column."""
    if draw_symbol is None and draw_symbols_for_column is None:
        raise ValueError("a scalar or per-column refill callback is required")
    rows, columns = grid.height, grid.width
    output = [[None for _ in range(columns)] for _ in range(rows)]
    for column in range(columns):
        survivors = [
            grid[Position(row, column)]
            for row in range(rows)
            if Position(row, column) not in removed
        ]
        gap_count = rows - len(survivors)
        if draw_symbols_for_column is not None:
            new_values = list(draw_symbols_for_column(column, gap_count))
            if len(new_values) != gap_count:
                raise ValueError(
                    f"column {column} refill returned {len(new_values)} symbols; "
                    f"expected {gap_count}"
                )
        else:
            new_values = [draw_symbol() for _ in range(gap_count)]
        for row, value in enumerate(new_values + survivors):
            output[row][column] = value
    return Grid(output)


def resolve_cascades(
    grid: Grid[str],
    draw_symbol: Callable[[], str] | None = None,
    rules: Rules = DEFAULT_RULES,
    free_spin: bool = False,
    draw_symbols_for_column: Callable[[int, int], Sequence[str]] | None = None,
) -> CascadeResult:
    """Evaluate/refill until no win remains; None cascade_limit means unlimited.

    Scatter accounting counts all initial Scatters plus each newly generated
    Scatter exactly once. A surviving Scatter is never recounted on later
    cascades. Free Spin retrigger Scatters remain on the final board; they are
    not removed or tumbled during retrigger processing.
    """
    if draw_symbol is None and draw_symbols_for_column is None:
        raise ValueError("a scalar or per-column refill callback is required")
    current = grid
    steps: list[CascadeStep] = []
    total = 0.0
    unique_scatters = sum(cell == "SCATTER" for row in grid.rows for cell in row)
    index = 0
    retrigger_scatter_count = 0

    def draw_and_count() -> str:
        nonlocal unique_scatters
        symbol = draw_symbol()
        if symbol == "SCATTER":
            unique_scatters += 1
        return symbol

    def draw_column_and_count(column: int, count: int) -> list[str]:
        nonlocal unique_scatters
        symbols = list(draw_symbols_for_column(column, count))
        unique_scatters += sum(symbol == "SCATTER" for symbol in symbols)
        return symbols

    while True:
        wins = evaluate_grid(current, rules)
        if not wins:
            if free_spin and unique_scatters in (3, 4):
                retrigger_scatter_count = unique_scatters
            break

        if rules.cascade_limit is not None and index >= rules.cascade_limit:
            return CascadeResult(
                grid, tuple(steps), total, current, True,
                unique_scatters, retrigger_scatter_count,
            )

        index += 1
        removed = {position for win in wins for position in win.positions}
        payout = sum(win.payout_x for win in wins)
        next_grid = tumble(
            current,
            removed,
            draw_and_count if draw_symbol is not None else None,
            draw_column_and_count if draw_symbols_for_column is not None else None,
        )
        steps.append(
            CascadeStep(index, wins, tuple(sorted(removed)), next_grid, payout, unique_scatters)
        )
        total += payout
        current = next_grid

    return CascadeResult(
        grid, tuple(steps), total, current, False,
        unique_scatters, retrigger_scatter_count,
    )
