"""Cluster evaluation with V1 same-symbol orthogonal adjacency only."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass

from .grid import Grid, Position, ORTHOGONAL
from .rules import DEFAULT_RULES, Rules, SymbolKind, payout_hundredths_for


@dataclass(frozen=True, slots=True)
class Win:
    symbol_id: str
    positions: tuple[Position, ...]
    cluster_size: int
    payout_hundredths: int

    @property
    def payout_x(self) -> float:
        """Compatibility display value; math consumers should use hundredths."""
        return self.payout_hundredths / 100.0


def evaluate_grid(
    grid: Grid[str], rules: Rules = DEFAULT_RULES
) -> tuple[Win, ...]:
    """Return all qualifying same-symbol clusters in configured symbol order.

    V1 has no Wild symbol and no substitution behavior. Scatter is non-paying
    and never participates in cluster formation.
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
    for symbol in rules.symbols:
        if symbol.kind is not SymbolKind.PAY:
            continue
        eligible_positions = {
            Position(row, column)
            for row in range(grid.height)
            for column in range(grid.width)
            if grid[Position(row, column)] == symbol.id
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
                size = len(component)
                payout = payout_hundredths_for(symbol.id, size, rules)
                if payout > 0:
                    wins.append(
                        Win(symbol.id, tuple(sorted(component)), size, payout)
                    )
    return tuple(wins)
