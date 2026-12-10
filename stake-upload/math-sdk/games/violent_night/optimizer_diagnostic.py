"""Run the pinned Stake Math SDK optimizer in a non-publishing diagnostic workspace.

The provisional paytable uses the pinned SDK/RGS 0.10x payout increment.

This entry point is deliberately separate from run.py. It creates temporary
books/configs in the ephemeral GitHub runner, executes the Rust optimizer for
all approved SDK modes, runs the SDK's RGS-format verification, and never
uploads to AWS/Studio or commits generated math files.
"""
from __future__ import annotations

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

from game_config import GameConfig
from game_optimization import OptimizationSetup
from gamestate import GameState
from optimization_program.run_script import OptimizationExecution
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs
from utils.rgs_verification import (
    execute_all_tests,
    get_risk_failures,
    verify_submission_limits,
)


MODES = ("base", "bonus_buy", "super_free_spins")
ROUNDS_PER_MODE = 50_000
THREADS = 4
# Five repeats deliberately exercise the SDK's multi-batch force-key lifecycle.
# VIOLENT NIGHT's BetMode adapter keeps the pinned SDK's keys mutable between batches.
BATCH_SIZE = 5_000
RUST_THREADS = 4
DIAGNOSTIC_OPTIMIZER_PARAMETERS = {
    "num_show": 100,
    "num_per_fence": 500,
    "sim_trials": 500,
}


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    library = root / "games" / "violent_night" / "library"
    library.mkdir(parents=True, exist_ok=True)

    config = GameConfig()
    OptimizationSetup(config)
    game = GameState(config)
    for mode in MODES:
        config.opt_params[mode]["parameters"].update(
            DIAGNOSTIC_OPTIMIZER_PARAMETERS
        )

    rust_version = subprocess.run(
        ["rustc", "--version"], check=True, capture_output=True, text=True
    ).stdout.strip()
    cargo_version = subprocess.run(
        ["cargo", "--version"], check=True, capture_output=True, text=True
    ).stdout.strip()

    rounds = {mode: ROUNDS_PER_MODE for mode in MODES}
    print(
        "NON-PUBLISHING DIAGNOSTIC ONLY: "
        f"{ROUNDS_PER_MODE:,} simulations per mode; "
        "no AWS/Studio upload will be attempted.",
        flush=True,
    )

    create_books(
        game,
        config,
        rounds,
        BATCH_SIZE,
        THREADS,
        True,
        False,
    )
    generate_configs(game)

    for mode in MODES:
        print(f"\n=== Rust optimizer diagnostic: {mode} ===", flush=True)
        OptimizationExecution.run_opt_single_mode(config, mode, RUST_THREADS)

    generate_configs(game)
    execute_all_tests(config)

    stats_path = library / "stats_summary.json"
    stats_data = json.loads(stats_path.read_text(encoding="utf-8"))
    stats_objects = [
        SimpleNamespace(**{**stats_data[mode], "name": mode})
        for mode in MODES
    ]
    submission_issues = verify_submission_limits(stats_objects)
    if submission_issues:
        raise RuntimeError(
            "Pinned SDK/RGS submission checks failed: " + "; ".join(submission_issues)
        )

    for mode in MODES:
        weighted_rtp = float(stats_data[mode]["rtp"])
        if not 0.960 <= weighted_rtp <= 0.967:
            raise RuntimeError(
                f"{mode} weighted RTP {weighted_rtp:.6%} is outside the "
                "pinned SDK submission band [96.0%, 96.7%]."
            )
        max_win_x = float(stats_data[mode]["max_win"]) / 100.0
        if max_win_x > config.wincap:
            raise RuntimeError(
                f"{mode} weighted LUT max win {max_win_x}x exceeds "
                f"the approved {config.wincap}x overall cap."
            )

    index_path = library / "publish_files" / "index.json"
    index_data = json.loads(index_path.read_text(encoding="utf-8"))
    index_modes = {item["name"]: item for item in index_data["modes"]}
    if set(index_modes) != set(MODES):
        raise RuntimeError(f"index.json mode mismatch: {sorted(index_modes)}")
    for mode in MODES:
        for key in ("events", "weights"):
            if not (index_path.parent / index_modes[mode][key]).is_file():
                raise RuntimeError(f"{mode} index entry points to missing {key} file")

    risk_failures = {
        stats.name: get_risk_failures(stats)
        for stats in stats_objects
    }
    summary = {
        "classification": "NON_PUBLISHING_DIAGNOSTIC",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pinned_math_sdk_commit": "141b4e89065ac4400769709a919259a923430c4d",
        "rust": rust_version,
        "cargo": cargo_version,
        "rounds_per_mode": ROUNDS_PER_MODE,
        "diagnostic_optimizer_parameters": DIAGNOSTIC_OPTIMIZER_PARAMETERS,
        "modes": list(MODES),
        "target_rtp": 0.965,
        "rgs_payout_increment": "0.10x",
        "rgs_format_verification": "passed",
        "submission_issues": submission_issues,
        "weighted_rtp_by_mode": {
            mode: stats_data[mode]["rtp"] for mode in MODES
        },
        "max_win_x_by_mode": {
            mode: float(stats_data[mode]["max_win"]) / 100.0 for mode in MODES
        },
        "risk_check_failures": risk_failures,
        "production_publish_authorized": False,
        "note": (
            "Generated files are diagnostic artifacts from provisional "
            "reels/paytable/optimizer parameters. They are not approved for "
            "Studio upload or production."
        ),
    }
    (library / "optimizer_diagnostic_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
