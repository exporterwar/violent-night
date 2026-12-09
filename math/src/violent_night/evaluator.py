"""Cluster evaluation with orthogonal adjacency and single-use Wild positions."""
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
    """Return all qualifying clusters in symbol order.

    Wild positions can substitute for any paying symbol, but each Wild position
    is assigned to at most one winning cluster per board evaluation. Assignment
    is deterministic in the configured paying-symbol order. Scatter never
    participates in a cluster and is never substituted.
    """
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
    claimed_wilds: set[Position] = set()
    for symbol in rules.symbols:
        if symbol.kind is not SymbolKind.PAY:
            continue
        eligible = {symbol.id}
        eligible_positions = {
            Position(row, column)
            for row in range(grid.height)
            for column in range(grid.width)
            if grid[Position(row, column)] == symbol.id
            or (
                grid[Position(row, column)] == "WILD"
                and Position(row, column) not in claimed_wilds
            )
        }
        visited: set[Position] = set()
        for row in range(grid.height):
            for column in range(grid.width):
                start = Position(row, column)
                if start in visited or start not in eligible_positions:
                    continue
                queue = deque([start])
                visited.add(start)
                component: list[Position] = []
                while queue:
                    current = queue.popleft()
                    component.append(current)
                    for neighbour in grid.neighbours(current, ORTHOGONAL):
                        if neighbour in eligible_positions and neighbour not in visited:
                            visited.add(neighbour)
                            queue.append(neighbour)
                if not any(grid[position] == symbol.id for position in component):
                    continue
                size = len(component)
                payout = payout_for(symbol.id, size, rules)
                if payout > 0:
                    positions = tuple(sorted(component))
                    wins.append(Win(symbol.id, positions, size, payout))
                    claimed_wilds.update(
                        position for position in positions if grid[position] == "WILD"
                    )
    return tuple(wins)
