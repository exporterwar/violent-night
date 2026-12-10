"""Run a non-publishing uniform-weight feasibility pilot for VIOLENT NIGHT.

This is a screening diagnostic, not a symbol-weight optimizer, Stake book
generator, weighted-LUT calculation, RTP certification or publishing path.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict

from .calibration import build_candidate_reel_sets
from .simulation import SimulationMode, simulate_paid_mode


UNIFORM_PAYING_WEIGHTS = {
    "A": 15,
    "K": 15,
    "Q": 15,
    "J": 15,
    "MASK": 15,
    "RAVEN": 15,
}


def run_pilot(mode: str, rounds: int, seed: int) -> dict:
    candidate_seed = seed + 500_000
    reel_sets = build_candidate_reel_sets(
        UNIFORM_PAYING_WEIGHTS,
        seed=candidate_seed,
    )
    hashes = {
        reel_set: hashlib.sha256(
            "\n".join(",".join(reel) for reel in reels).encode("utf-8")
        ).hexdigest()
        for reel_set, reels in reel_sets.items()
    }
    report = simulate_paid_mode(
        SimulationMode(mode),
        rounds=rounds,
        seed=seed,
        reel_strips=reel_sets,
    )
    return {
        "classification": "NON_PUBLISHING_SYMBOL_WEIGHT_FEASIBILITY_PILOT",
        "mode": mode,
        "rounds": rounds,
        "simulation_seed": seed,
        "candidate_seed": candidate_seed,
        "paying_symbol_weights": UNIFORM_PAYING_WEIGHTS,
        "locked_feature_symbol_weights": {"WILD": 3, "SCATTER": 2},
        "stops_per_reel": 95,
        "candidate_reel_sha256": hashes,
        "report": asdict(report),
        "canonical_reels_modified": False,
        "stake_books_generated": False,
        "stake_luts_generated": False,
        "production_publish_authorized": False,
        "note": (
            "Uniform six-symbol candidate only. The candidate exists in memory; "
            "this diagnostic does not change canonical BR0/FR0 files and does "
            "not establish weighted-LUT RTP."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a non-publishing uniform symbol-weight feasibility pilot"
    )
    parser.add_argument(
        "--mode",
        choices=[item.value for item in (
            SimulationMode.BASE,
            SimulationMode.BONUS_BUY,
            SimulationMode.SUPER_FREE_SPINS,
        )],
        required=True,
    )
    parser.add_argument("--rounds", type=int, required=True)
    parser.add_argument("--seed", type=int, required=True)
    args = parser.parse_args()
    if args.rounds < 1:
        parser.error("--rounds must be positive")
    print(json.dumps(run_pilot(args.mode, args.rounds, args.seed), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
