"""Run the pinned Stake Math SDK optimizer in a non-publishing diagnostic workspace.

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

from game_config import GameConfig
from game_optimization import OptimizationSetup
from gamestate import GameState
from optimization_program.run_script import OptimizationExecution
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs
from utils.rgs_verification import execute_all_tests


MODES = ("base", "bonus_buy", "super_free_spins")
ROUNDS_PER_MODE = 100_000
THREADS = 4
BATCH_SIZE = 5_000
RUST_THREADS = 4


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    library = root / "games" / "violent_night" / "library"
    library.mkdir(parents=True, exist_ok=True)

    config = GameConfig()
    OptimizationSetup(config)
    game = GameState(config)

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

    summary = {
        "classification": "NON_PUBLISHING_DIAGNOSTIC",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pinned_math_sdk_commit": "141b4e89065ac4400769709a919259a923430c4d",
        "rust": rust_version,
        "cargo": cargo_version,
        "rounds_per_mode": ROUNDS_PER_MODE,
        "modes": list(MODES),
        "target_rtp": 0.965,
        "rgs_format_verification": "passed",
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
