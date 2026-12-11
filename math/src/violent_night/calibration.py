"""Non-publishing structural reel-strip builder for VIOLENT NIGHT V1.

This module accepts explicit eight-symbol count vectors supplied by an approved
calibration input. It does not define or recommend any production counts,
payouts, reel lengths, run limits, or Scatter spacing. Candidate strips remain
in memory and this module never edits canonical CSV files or creates Stake
books/LUTs.
"""
from __future__ import annotations

import random
from collections import Counter
from collections.abc import Mapping


V1_REEL_SYMBOLS = ("A", "K", "Q", "J", "MASK", "RAVEN", "SKULL", "S")
V1_PAYING_SYMBOLS = V1_REEL_SYMBOLS[:-1]
V1_SCATTER_SYMBOL = "S"


def validate_symbol_counts(
    symbol_counts: Mapping[str, int],
    stops_per_reel: int | None = None,
) -> dict[str, int]:
    """Validate a complete, explicit V1 symbol-count vector.

    All eight V1 symbols must have positive integer counts. No default count,
    reel length, WILD replacement, or implied SKULL weight is supplied.
    """
    if set(symbol_counts) != set(V1_REEL_SYMBOLS):
        missing = sorted(set(V1_REEL_SYMBOLS) - set(symbol_counts))
        unknown = sorted(set(symbol_counts) - set(V1_REEL_SYMBOLS))
        raise ValueError(
            f"counts must define exactly the eight V1 reel symbols; "
            f"missing={missing}, unknown={unknown}"
        )

    normalized: dict[str, int] = {}
    for symbol in V1_REEL_SYMBOLS:
        value = symbol_counts[symbol]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{symbol} count must be a positive integer")
        normalized[symbol] = value

    actual_total = sum(normalized.values())
    if stops_per_reel is not None:
        if (
            isinstance(stops_per_reel, bool)
            or not isinstance(stops_per_reel, int)
            or stops_per_reel <= 0
        ):
            raise ValueError("stops_per_reel must be a positive integer")
        if actual_total != stops_per_reel:
            raise ValueError(
                f"symbol counts sum to {actual_total}, expected {stops_per_reel}"
            )
    return normalized


def _valid_reel(
    strip: tuple[str, ...],
    max_identical_run: int | None = None,
    minimum_scatter_spacing: int | None = None,
) -> bool:
    """Apply only optional structural constraints explicitly supplied by caller."""
    if not strip:
        return False

    if max_identical_run is not None:
        if max_identical_run < 1:
            raise ValueError("max_identical_run must be positive or None")
        run = 1
        maximum_run = 1
        for index in range(1, 2 * len(strip)):
            if strip[index % len(strip)] == strip[(index - 1) % len(strip)]:
                run += 1
                maximum_run = max(maximum_run, run)
            else:
                run = 1
        if maximum_run > max_identical_run:
            return False

    if minimum_scatter_spacing is not None:
        if minimum_scatter_spacing < 1:
            raise ValueError("minimum_scatter_spacing must be positive or None")
        positions = [
            index for index, symbol in enumerate(strip)
            if symbol == V1_SCATTER_SYMBOL
        ]
        if len(positions) > 1:
            for index, position in enumerate(positions):
                next_position = positions[(index + 1) % len(positions)]
                distance = (next_position - position) % len(strip)
                if distance < minimum_scatter_spacing:
                    return False
    return True


def build_candidate_reel_sets(
    symbol_counts: Mapping[str, int],
    seed: int,
    stops_per_reel: int | None = None,
    max_identical_run: int | None = None,
    minimum_scatter_spacing: int | None = None,
    max_attempts_per_reel: int = 20_000,
) -> dict[str, tuple[tuple[str, ...], ...]]:
    """Build deterministic in-memory BR0/FR0 strips from explicit V1 counts.

    Seven reels are built for each set. The caller must supply all eight symbol
    counts and may optionally supply a strip length and ordering constraints.
    This helper does not assert that the supplied inputs are owner-approved.
    """
    counts = validate_symbol_counts(symbol_counts, stops_per_reel)
    if (
        isinstance(max_attempts_per_reel, bool)
        or not isinstance(max_attempts_per_reel, int)
        or max_attempts_per_reel < 1
    ):
        raise ValueError("max_attempts_per_reel must be a positive integer")

    bag = [
        symbol
        for symbol in V1_REEL_SYMBOLS
        for _ in range(counts[symbol])
    ]
    result: dict[str, tuple[tuple[str, ...], ...]] = {}
    for reel_set_index, reel_set in enumerate(("BR0", "FR0")):
        reels = []
        for reel_index in range(7):
            rng = random.Random(
                seed + reel_set_index * 1_000_003 + reel_index * 10_007
            )
            candidate = list(bag)
            for _ in range(max_attempts_per_reel):
                rng.shuffle(candidate)
                strip = tuple(candidate)
                if _valid_reel(
                    strip,
                    max_identical_run=max_identical_run,
                    minimum_scatter_spacing=minimum_scatter_spacing,
                ):
                    reels.append(strip)
                    break
            else:
                raise RuntimeError(
                    f"could not construct valid {reel_set} reel {reel_index} "
                    f"after {max_attempts_per_reel} attempts"
                )
        result[reel_set] = tuple(reels)

    expected = Counter(counts)
    for reel_set, reels in result.items():
        for reel_index, strip in enumerate(reels):
            if Counter(strip) != expected or not _valid_reel(
                strip,
                max_identical_run=max_identical_run,
                minimum_scatter_spacing=minimum_scatter_spacing,
            ):
                raise AssertionError(
                    f"invalid candidate {reel_set} reel {reel_index}"
                )
    return result
