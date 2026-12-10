"""Stake Engine Math SDK entry point for VIOLENT NIGHT.

Outcome generation is intentionally gated until the SDK adapter implements
full parity with stake-upload/spec/OWNER_APPROVED_RULESET.md and its reel
strips, per-connection multipliers, Scatter lifecycle and mode distributions
are verified. Do not generate publish files from provisional rules.
"""
from game_config import GameConfig


SDK_RULES_PARITY_VERIFIED = False


if __name__ == "__main__":
    config = GameConfig()
    if not SDK_RULES_PARITY_VERIFIED:
        raise SystemExit(
            "VIOLENT NIGHT SDK book generation is blocked: SDK gameplay parity, "
            "reel-strip cleanup, mode calibration and event mapping are not verified. "
            "See stake-upload/spec/OWNER_APPROVED_RULESET.md."
        )

    # Enable only after the parity gate is reviewed and changed with evidence.
    from gamestate import GameState
    from src.state.run_sims import create_books
    from src.write_data.write_configs import generate_configs
    from utils.rgs_verification import execute_all_tests

    gamestate = GameState(config)
    rounds = {
        "base": 10_000_000,
        "bonus_buy": 1_000_000,
        "super_free_spins": 1_000_000,
    }
    create_books(
        gamestate, config, rounds,
        50_000, 10, True, False,
    )
    generate_configs(gamestate)
    execute_all_tests(config)
