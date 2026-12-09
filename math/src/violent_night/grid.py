"""Deterministic grid and cluster primitives for VIOLENT NIGHT.

Game-specific choices remain explicit inputs; no paytable or symbol rules are
hard-coded into this reusable algorithm.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Generic, Iterable, Sequence, TypeVar

T = TypeVar("T")
ORTHOGONAL = ((-1, 0), (1, 0), (0, -1), (0, 1))


@dataclass(frozen=True, slots=True, order=True)
class Position:
    row: int
    column: int


@dataclass(frozen=True, slots=True)
class Cluster(Generic[T]):
    symbol: T
    positions: tuple[Position, ...]


class Grid(Generic[T]):
    """Immutable rectangular grid backed by tuples."""

    def __init__(self, rows: Sequence[Sequence[T]]) -> None:
        if not rows or not rows[0]:
            raise ValueError("grid must contain at least one cell")
        width = len(rows[0])
        if any(len(row) != width for row in rows):
            raise ValueError("grid rows must all have the same width")
        self._rows = tuple(tuple(row) for row in rows)

    @property
    def height(self) -> int:
        return len(self._rows)

    @property
    def width(self) -> int:
        return len(self._rows[0])

    @property
    def rows(self) -> tuple[tuple[T, ...], ...]:
        return self._rows

    def __getitem__(self, position: Position) -> T:
        return self._rows[position.row][position.column]

    def contains(self, position: Position) -> bool:
        return 0 <= position.row < self.height and 0 <= position.column < self.width

    def neighbours(
        self, position: Position, offsets: Iterable[tuple[int, int]] = ORTHOGONAL
    ) -> tuple[Position, ...]:
        return tuple(
            candidate
            for dr, dc in offsets
            if self.contains(candidate := Position(position.row + dr, position.column + dc))
        )


def find_clusters(
    grid: Grid[T],
    minimum_size: int,
    adjacency: Iterable[tuple[int, int]] = ORTHOGONAL,
) -> tuple[Cluster[T], ...]:
    """Return connected same-symbol components meeting minimum_size.

    Minimum size and adjacency are explicit parameters, not hidden game rules.
    """
    if minimum_size < 1:
        raise ValueError("minimum_size must be at least 1")
    offsets = tuple(adjacency)
    if not offsets:
        raise ValueError("adjacency must contain at least one offset")

    visited: set[Position] = set()
    clusters: list[Cluster[T]] = []
    for row in range(grid.height):
        for column in range(grid.width):
            start = Position(row, column)
            if start in visited:
                continue
            symbol = grid[start]
            queue: deque[Position] = deque([start])
            visited.add(start)
            component: list[Position] = []
            while queue:
                current = queue.popleft()
                component.append(current)
                for neighbour in grid.neighbours(current, offsets):
                    if neighbour not in visited and grid[neighbour] == symbol:
                        visited.add(neighbour)
                        queue.append(neighbour)
            if len(component) >= minimum_size:
                clusters.append(Cluster(symbol, tuple(sorted(component))))
    return tuple(clusters)
