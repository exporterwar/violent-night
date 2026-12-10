"""Stake Engine Math SDK entry point for VIOLENT NIGHT.

Outcome generation remains intentionally gated until full SDK rules parity,
reel calibration, generated-book event mapping and RGS contracts are verified.
The complete pipeline below is prepared but must not run while the gate is false.
"""
from game_config import GameConfig


SDK_RULES_PARITY_VERIFIED = False

# Owner-approved Q5: each paid mode receives 10 million complete paid rounds.
ROUND_COUNTS = {
    "base": 10_000_000,
    "bonus_buy": 10_000_000,
    "super_free_spins": 10_000_000,
}


def main() -> None:
    config = GameConfig()
    if not SDK_RULES_PARITY_VERIFIED:
        raise SystemExit(
            "VIOLENT NIGHT SDK book generation is blocked: full gameplay parity, "
            "weighted-LUT validation, Web SDK event mapping and RGS contracts "
            "are not verified. No books or publish files were generated."
        )

    # Import execution components only after the explicit parity gate.
    from game_optimization import OptimizationSetup
    from gamestate import GameState
    from optimization_program.run_script import OptimizationExecution
    from src.state.run_sims import create_books
    from src.write_data.write_configs import generate_configs
    from utils.rgs_verification import execute_all_tests

    OptimizationSetup(config)
    gamestate = GameState(config)

    rounds = ROUND_COUNTS
    target_modes = list(rounds)
    num_threads = 10
    rust_threads = 20
    batching_size = 50_000
    compression = True
    profiling = False

    create_books(
        gamestate,
        config,
        rounds,
        batching_size,
        num_threads,
        compression,
        profiling,
    )
    generate_configs(gamestate)
    OptimizationExecution().run_all_modes(config, target_modes, rust_threads)
    generate_configs(gamestate)
    execute_all_tests(config)


if __name__ == "__main__":
    main()
