"""Reproducible base-game Monte Carlo runner.

This is a diagnostic harness, not a complete RTP certification tool. It models
paid base spins only; free spins, Bonus Buy and Super Spins are not included.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import asdict, dataclass

from .cascade import resolve_cascades
from .rng import generate_grid, make_symbol_drawer
from .rules import DEFAULT_RULES, Rules


@dataclass(frozen=True, slots=True)
class SimulationReport:
    seed: int
    spins: int
    total_wager_x: float
    total_return_x: float
    observed_rtp: float
    hit_frequency: float
    average_win_per_spin_x: float
    sample_variance_x2: float
    standard_error_rtp: float
    maximum_win_x: float
    max_win_cap_hits: int
    average_cascades_per_spin: float


def simulate_base_game(
    spins: int,
    seed: int,
    rules: Rules = DEFAULT_RULES,
) -> SimulationReport:
    if spins < 1:
        raise ValueError("spins must be positive")
    rng = random.Random(seed)
    returns: list[float] = []
    cascade_count = 0
    cap_hits = 0
    for _ in range(spins):
        board = generate_grid(rng, rules)
        result = resolve_cascades(board, make_symbol_drawer(rng, rules), rules)
        payout = min(result.total_payout_x, float(rules.max_win_x))
        if result.total_payout_x >= rules.max_win_x:
            cap_hits += 1
        returns.append(payout)
        cascade_count += len(result.steps)

    mean = sum(returns) / spins
    variance = sum((value - mean) ** 2 for value in returns) / (spins - 1) if spins > 1 else 0.0
    standard_error = math.sqrt(variance / spins)
    return SimulationReport(
        seed=seed,
        spins=spins,
        total_wager_x=float(spins),
        total_return_x=sum(returns),
        observed_rtp=mean,
        hit_frequency=sum(value > 0 for value in returns) / spins,
        average_win_per_spin_x=mean,
        sample_variance_x2=variance,
        standard_error_rtp=standard_error,
        maximum_win_x=max(returns, default=0.0),
        max_win_cap_hits=cap_hits,
        average_cascades_per_spin=cascade_count / spins,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run seeded VIOLENT NIGHT base-game simulation")
    parser.add_argument("--spins", type=int, default=100_000)
    parser.add_argument("--seed", type=int, default=20261210)
    args = parser.parse_args()
    report = simulate_base_game(args.spins, args.seed)
    print(json.dumps(asdict(report), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
