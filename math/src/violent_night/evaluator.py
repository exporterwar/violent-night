"""Cluster-pay evaluation with Wild substitution for VIOLENT NIGHT.

Wilds may substitute for one paying symbol at a time. A Wild can therefore
participate in more than one symbol's evaluated win (a common cluster-game
interpretation); this is provisional and must be confirmed against final rules.
Scatter and Chaser never participate in paying clusters.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from .grid import Grid, Position, ORTHOGONAL
from .rules import DEFAULT_RULES, Rules, SymbolKind, payout_for


@dataclass(frozen=True, slots=True)
class Win:
    symbol_id: str
    positions: tuple[Position, ...]
    cluster_size: int
    payout_x: float


def evaluate_grid(
    grid: Grid[str], rules: Rules = DEFAULT_RULES
) -> tuple[Win, ...]:
    """Return all qualifying symbol clusters in deterministic symbol order."""
    if (grid.height, grid.width) != (rules.rows, rules.columns):
        raise ValueError(
            f"expected {rules.rows}x{rules.columns} grid, "
            f"got {grid.height}x{grid.width}"
        )

    symbol_map = {symbol.id: symbol for symbol in rules.symbols}
    unknown = {cell for row in grid.rows for cell in row} - set(symbol_map)
    if unknown:
        raise ValueError(f"unknown symbols in grid: {sorted(unknown)}")

    wins: list[Win] = []
    for symbol in rules.symbols:
        if symbol.kind is not SymbolKind.PAY:
            continue
        eligible = {symbol.id, "WILD"}
        visited: set[Position] = set()
        for row in range(grid.height):
            for column in range(grid.width):
                start = Position(row, column)
                if start in visited or grid[start] not in eligible:
                    continue
                queue = deque([start])
                visited.add(start)
                component: list[Position] = []
                while queue:
                    current = queue.popleft()
                    component.append(current)
                    for neighbour in grid.neighbours(current, ORTHOGONAL):
                        if neighbour not in visited and grid[neighbour] in eligible:
                            visited.add(neighbour)
                            queue.append(neighbour)
                size = len(component)
                # A Wild-only component is not a paying-symbol cluster.
                if not any(grid[position] == symbol.id for position in component):
                    continue
                payout = payout_for(symbol.id, size, rules)
                if payout > 0:
                    wins.append(
                        Win(symbol.id, tuple(sorted(component)), size, payout)
                    )
    return tuple(wins)
