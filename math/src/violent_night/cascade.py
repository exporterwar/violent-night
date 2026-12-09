"""Deterministic, unbounded tumble resolution with per-spin Scatter accounting."""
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
    unique_scatter_count: int = 0
    is_scatter_clear: bool = False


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
    draw_symbol: Callable[[], str],
) -> Grid[str]:
    """Remove all winning positions simultaneously, apply gravity, refill at top."""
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
    free_spin: bool = False,
) -> CascadeResult:
    """Evaluate/refill until no win remains; None cascade_limit means unlimited.

    Scatter accounting counts all initial Scatters plus each newly generated
    Scatter exactly once. A surviving Scatter is never recounted on later
    cascades. A finite limit remains available only for explicit test fixtures.
    """
    current = grid
    steps: list[CascadeStep] = []
    total = 0.0
    unique_scatters = sum(cell == "SCATTER" for row in grid.rows for cell in row)
    index = 0
    retrigger_scatter_count = 0
    scatter_clear_done = False

    def draw_and_count() -> str:
        nonlocal unique_scatters
        symbol = draw_symbol()
        if symbol == "SCATTER":
            unique_scatters += 1
        return symbol

    while True:
        wins = evaluate_grid(current, rules)
        if not wins:
            # Free Spin retrigger Scatters are removed only after the normal
            # win/cascade chain has completed. Their count is snapshotted
            # before clearing so new refill Scatters cannot create a second
            # retrigger in the same Free Spin.
            if free_spin and not scatter_clear_done and unique_scatters in (3, 4):
                retrigger_scatter_count = unique_scatters
                removed_scatters = {
                    Position(row, column)
                    for row in range(current.height)
                    for column in range(current.width)
                    if current[Position(row, column)] == "SCATTER"
                }
                if removed_scatters:
                    if rules.cascade_limit is not None and index >= rules.cascade_limit:
                        return CascadeResult(
                            grid, tuple(steps), total, current, True,
                            unique_scatters, retrigger_scatter_count,
                        )
                    index += 1
                    current = tumble(current, removed_scatters, draw_and_count)
                    scatter_clear_done = True
                    steps.append(CascadeStep(
                        index, (), tuple(sorted(removed_scatters)), current, 0.0,
                        unique_scatters, True,
                    ))
                    continue
            break

        if rules.cascade_limit is not None and index >= rules.cascade_limit:
            return CascadeResult(
                grid, tuple(steps), total, current, True,
                unique_scatters, retrigger_scatter_count,
            )

        index += 1
        removed = {position for win in wins for position in win.positions}
        payout = sum(win.payout_x for win in wins)
        next_grid = tumble(current, removed, draw_and_count)
        steps.append(
            CascadeStep(index, wins, tuple(sorted(removed)), next_grid, payout, unique_scatters)
        )
        total += payout
        current = next_grid

    return CascadeResult(
        grid, tuple(steps), total, current, False,
        unique_scatters, retrigger_scatter_count,
    )
