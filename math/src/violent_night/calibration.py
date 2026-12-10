"""Non-publishing reel-weight feasibility tools for VIOLENT NIGHT V1.

Only the six paying-symbol stop counts are variable. WILD and SCATTER counts
remain locked to the owner-approved values. Candidate strips are generated in
memory; this module never edits canonical CSV files or creates Stake books/LUTs.
"""
from __future__ import annotations

import random
from collections import Counter
from collections.abc import Mapping

from .rules import DEFAULT_RULES, Rules


def _valid_reel(strip: tuple[str, ...]) -> bool:
    """Match the current reel constraints: max three identical, unstacked Scatters."""
    if not strip:
        return False
    run = 1
    maximum_run = 1
    for index in range(1, 2 * len(strip)):
        if strip[index % len(strip)] == strip[(index - 1) % len(strip)]:
            run += 1
            maximum_run = max(maximum_run, run)
        else:
            run = 1
    if maximum_run > 3:
        return False
    scatter_positions = [
        index for index, symbol in enumerate(strip) if symbol == "SCATTER"
    ]
    if len(scatter_positions) != 2:
        return False
    distance = (scatter_positions[1] - scatter_positions[0]) % len(strip)
    return min(distance, len(strip) - distance) >= 7


def validate_paying_weights(
    paying_weights: Mapping[str, int],
    rules: Rules = DEFAULT_RULES,
) -> dict[str, int]:
    """Validate six positive integer weights while locking WILD/SCATTER and reel length."""
    paying_symbols = [
        symbol.id for symbol in rules.symbols
        if symbol.kind.value == "pay"
    ]
    if set(paying_weights) != set(paying_symbols):
        raise ValueError(
            f"weights must contain exactly the six paying symbols: {paying_symbols}"
        )
    normalized: dict[str, int] = {}
    for symbol in paying_symbols:
        value = paying_weights[symbol]
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{symbol} weight must be a positive integer")
        normalized[symbol] = value

    locked = {
        symbol.id: symbol.weight
        for symbol in rules.symbols
        if symbol.kind.value != "pay"
    }
    if locked != {"WILD": 3, "SCATTER": 2}:
        raise ValueError(
            "V1 feasibility search locks WILD=3 and SCATTER=2 stops per reel"
        )
    total = sum(normalized.values()) + sum(locked.values())
    if total != 95:
        raise ValueError(
            f"candidate reel must contain 95 stops per reel; received {total}"
        )
    return normalized


def build_candidate_reel_sets(
    paying_weights: Mapping[str, int],
    seed: int,
    rules: Rules = DEFAULT_RULES,
    max_attempts_per_reel: int = 20_000,
) -> dict[str, tuple[tuple[str, ...], ...]]:
    """Build deterministic in-memory BR0/FR0 strips for a weight candidate.

    Each of seven reels contains the requested exact symbol counts. BR0 and FR0
    receive different deterministic orderings while preserving the same counts.
    No canonical repository reel file is modified.
    """
    weights = validate_paying_weights(paying_weights, rules)
    counts = {
        **weights,
        "WILD": 3,
        "SCATTER": 2,
    }
    bag = [
        symbol
        for symbol, count in counts.items()
        for _ in range(count)
    ]
    if len(bag) != 95:
        raise AssertionError("candidate strip construction must contain 95 stops")

    result: dict[str, tuple[tuple[str, ...], ...]] = {}
    for reel_set_index, reel_set in enumerate(("BR0", "FR0")):
        reels = []
        for reel_index in range(rules.columns):
            rng = random.Random(
                seed + reel_set_index * 1_000_003 + reel_index * 10_007
            )
            candidate = list(bag)
            for _ in range(max_attempts_per_reel):
                rng.shuffle(candidate)
                strip = tuple(candidate)
                if _valid_reel(strip):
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
            if Counter(strip) != expected or not _valid_reel(strip):
                raise AssertionError(
                    f"invalid candidate {reel_set} reel {reel_index}"
                )
    return result
