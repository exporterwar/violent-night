"""Experimental, non-publishing reel-distribution sensitivity diagnostic.

This is NOT Stake Engine RTP optimization. Stake's native optimizer reweights
pre-generated outcome rows in the LUT. This experiment only measures how
alternative reel compositions change the unweighted diagnostic distribution.
WILD=3 and SCATTER=2 remain fixed; candidate reels exist only in memory.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from dataclasses import asdict

from .calibration import build_candidate_reel_sets
from .simulation import SimulationMode, simulate_paid_mode
from .rules import DEFAULT_RULES


PAYING_SYMBOLS = ("A", "K", "Q", "J", "MASK", "RAVEN")
TARGET_RTP = DEFAULT_RULES.target_rtp
LOCKED_TOTAL = 90


def _as_tuple(weights: dict[str, int]) -> tuple[int, ...]:
    return tuple(int(weights[symbol]) for symbol in PAYING_SYMBOLS)


def _as_dict(values: tuple[int, ...]) -> dict[str, int]:
    return dict(zip(PAYING_SYMBOLS, values, strict=True))


def _normalize_positive(values: list[float]) -> tuple[int, ...]:
    """Largest-remainder normalization to 90 stops with every symbol positive."""
    if len(values) != len(PAYING_SYMBOLS) or any(value <= 0 for value in values):
        raise ValueError("six positive values are required")
    remaining = LOCKED_TOTAL - len(values)
    total = sum(values)
    scaled = [value / total * remaining for value in values]
    floors = [math.floor(value) for value in scaled]
    remainders = [value - floor for value, floor in zip(scaled, floors, strict=True)]
    for index in range(len(floors)):
        floors[index] += 1
    extra = LOCKED_TOTAL - sum(floors)
    order = sorted(
        range(len(remainders)),
        key=lambda index: (remainders[index], -index),
        reverse=True,
    )
    for index in order[:extra]:
        floors[index] += 1
    return tuple(floors)


def _mutate(
    parent: tuple[int, ...],
    rng: random.Random,
    transfers: int = 4,
) -> tuple[int, ...]:
    values = list(parent)
    for _ in range(transfers):
        donors = [index for index, value in enumerate(values) if value > 1]
        donor = rng.choice(donors)
        receivers = [index for index in range(len(values)) if index != donor]
        receiver = rng.choice(receivers)
        amount = rng.randint(1, min(20, values[donor] - 1))
        values[donor] -= amount
        values[receiver] += amount
    return tuple(values)


def _crossover(
    first: tuple[int, ...],
    second: tuple[int, ...],
    rng: random.Random,
) -> tuple[int, ...]:
    values = [
        float(first[index] if rng.random() < 0.5 else second[index])
        for index in range(len(PAYING_SYMBOLS))
    ]
    return _normalize_positive(values)


def _reel_hashes(reel_sets) -> dict[str, str]:
    return {
        reel_set: hashlib.sha256(
            "\n".join(",".join(reel) for reel in reels).encode("utf-8")
        ).hexdigest()
        for reel_set, reels in reel_sets.items()
    }


def _evaluate(
    weights: tuple[int, ...],
    candidate_seed: int,
    simulation_seeds: dict[str, int],
    base_rounds: int,
    feature_rounds: int,
) -> dict:
    weight_map = _as_dict(weights)
    reels = build_candidate_reel_sets(weight_map, candidate_seed)
    rounds = {
        "base": base_rounds,
        "bonus_buy": feature_rounds,
        "super_free_spins": feature_rounds,
    }
    reports = {}
    for mode in (
        SimulationMode.BASE,
        SimulationMode.BONUS_BUY,
        SimulationMode.SUPER_FREE_SPINS,
    ):
        report = simulate_paid_mode(
            mode,
            rounds=rounds[mode.value],
            seed=simulation_seeds[mode.value],
            reel_strips=reels,
        )
        reports[mode.value] = asdict(report)

    log_errors = {
        mode: math.log(max(float(report["observed_rtp"]), 1e-12) / TARGET_RTP)
        for mode, report in reports.items()
    }
    score = sum(error * error for error in log_errors.values())
    return {
        "weights": weight_map,
        "score": score,
        "log_rtp_errors": log_errors,
        "observed_rtp_percent": {
            mode: report["observed_rtp_percent"]
            for mode, report in reports.items()
        },
        "median_return_x": {
            mode: report["p50_round_win_x"]
            for mode, report in reports.items()
        },
        "rounds": rounds,
        "reel_sha256": _reel_hashes(reels),
    }


def run_search(
    population_size: int = 16,
    generations: int = 3,
    base_rounds: int = 500,
    feature_rounds: int = 200,
    seed: int = 20261230,
) -> dict:
    if population_size < 4 or generations < 1:
        raise ValueError("population_size must be >=4 and generations >=1")
    if base_rounds < 1 or feature_rounds < 1:
        raise ValueError("round counts must be positive")

    rng = random.Random(seed)
    candidate_seed = seed + 500_000
    simulation_seeds = {
        "base": seed + 101,
        "bonus_buy": seed + 102,
        "super_free_spins": seed + 103,
    }

    # Include broad and highly skewed compositions so the first generation
    # explores more than near-uniform distributions.
    initial = [
        (10, 12, 14, 16, 18, 20),
        (15, 15, 15, 15, 15, 15),
        (30, 25, 15, 10, 6, 4),
        (24, 20, 16, 12, 10, 8),
        (40, 20, 12, 8, 6, 4),
        (50, 15, 10, 7, 5, 3),
        (3, 5, 10, 15, 25, 32),
        (80, 2, 2, 2, 2, 2),
        (70, 4, 4, 4, 4, 4),
        (60, 6, 6, 6, 6, 6),
        (45, 9, 9, 9, 9, 9),
        (2, 2, 2, 2, 2, 80),
        (4, 4, 4, 4, 4, 70),
        (9, 9, 9, 9, 9, 45),
    ]
    population = list(dict.fromkeys(initial))
    while len(population) < population_size:
        cuts = sorted(rng.sample(range(1, LOCKED_TOTAL), len(PAYING_SYMBOLS) - 1))
        boundaries = [0, *cuts, LOCKED_TOTAL]
        population.append(tuple(
            boundaries[index + 1] - boundaries[index]
            for index in range(len(PAYING_SYMBOLS))
        ))
    population = population[:population_size]

    history = []
    best_by_tuple = {}
    for generation in range(generations):
        evaluated = []
        for weights in population:
            key = tuple(weights)
            if key not in best_by_tuple:
                best_by_tuple[key] = _evaluate(
                    key, candidate_seed, simulation_seeds,
                    base_rounds, feature_rounds,
                )
            evaluated.append(best_by_tuple[key])
        evaluated.sort(key=lambda item: item["score"])
        history.append({
            "generation": generation,
            "best_score": evaluated[0]["score"],
            "best_weights": evaluated[0]["weights"],
            "best_rtp_percent": evaluated[0]["observed_rtp_percent"],
        })

        if generation + 1 == generations:
            break

        elite_count = max(2, population_size // 2)
        elite = [tuple(
            evaluated[index]["weights"][symbol]
            for symbol in PAYING_SYMBOLS
        ) for index in range(elite_count)]
        next_population = list(elite)
        while len(next_population) < population_size:
            first = rng.choice(elite)
            second = rng.choice(elite)
            child = _crossover(first, second, rng)
            child = _mutate(child, rng, transfers=rng.randint(2, 6))
            if child not in next_population:
                next_population.append(child)
        population = next_population

    # Local refinement around the best GA candidate: shift one stop from
    # a higher-paying symbol toward A/K while preserving all locked mechanics.
    ga_best = min(best_by_tuple.values(), key=lambda item: item["score"])
    ga_best_tuple = tuple(
        ga_best["weights"][symbol] for symbol in PAYING_SYMBOLS
    )
    local_refinement_candidates = []
    for donor in range(1, len(PAYING_SYMBOLS)):
        for receiver in (0, 1):
            if donor == receiver:
                continue
            for transfer in (1, 4, 12, 24):
                if ga_best_tuple[donor] <= transfer:
                    continue
                neighbor = list(ga_best_tuple)
                neighbor[donor] -= transfer
                neighbor[receiver] += transfer
                local_refinement_candidates.append(tuple(neighbor))

    for weights in local_refinement_candidates:
        if weights not in best_by_tuple:
            best_by_tuple[weights] = _evaluate(
                weights, candidate_seed, simulation_seeds,
                base_rounds, feature_rounds,
            )

    ranked = sorted(best_by_tuple.values(), key=lambda item: item["score"])
    return {
        "classification": "NON_PUBLISHING_REEL_DISTRIBUTION_SENSITIVITY_EXPERIMENT",
        "algorithm": "exploratory GA/local search over reel composition; not the Stake weighted-LUT optimizer",
        "seed": seed,
        "candidate_reel_seed": candidate_seed,
        "simulation_seeds": simulation_seeds,
        "population_size": population_size,
        "generations": generations,
        "base_rounds_per_candidate": base_rounds,
        "feature_rounds_per_candidate": feature_rounds,
        "target_rtp_percent": TARGET_RTP * 100,
        "fixed_symbols": {"WILD": 3, "SCATTER": 2},
        "paytable_and_gameplay_mechanics_changed": False,
        "canonical_reels_modified": False,
        "stake_books_generated": False,
        "stake_luts_generated": False,
        "production_publish_authorized": False,
        "history": history,
        "evaluated_candidate_count": len(best_by_tuple),
        "local_refinement_method": "1, 4, 12 and 24-stop transfers from non-A symbols to A/K around the best GA candidate",
        "local_refinement_candidate_count": len(local_refinement_candidates),
        "ranked_candidates": ranked,
        "note": (
            "Reel-sensitivity diagnostic only, not an RTP feasibility verdict. "
            "Candidate reel order is generated deterministically in memory. "
            "Official Stake RTP is calculated from weighted outcome rows after books "
            "are generated and the pinned SDK optimizer adjusts LUT weights."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run experimental reel-distribution sensitivity diagnostic; not Stake RTP optimization"
    )
    parser.add_argument("--population", type=int, default=16)
    parser.add_argument("--generations", type=int, default=3)
    parser.add_argument("--base-rounds", type=int, default=500)
    parser.add_argument("--feature-rounds", type=int, default=200)
    parser.add_argument("--seed", type=int, default=20261230)
    args = parser.parse_args()
    print(json.dumps(run_search(
        population_size=args.population,
        generations=args.generations,
        base_rounds=args.base_rounds,
        feature_rounds=args.feature_rounds,
        seed=args.seed,
    ), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
