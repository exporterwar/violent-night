"""Entry point for the pinned Stake Engine Math SDK.

Run from the Math SDK repository root after copying this directory to
games/violent_night/. This stage creates diagnostic books and SDK configs.
RTP optimization is deliberately not invoked until per-mode distributions
and optimization conditions have been reviewed and implemented.
"""
from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs
from utils.rgs_verification import execute_all_tests


if __name__ == "__main__":
    config = GameConfig()
    gamestate = GameState(config)
    rounds = {
        "base": 10_000_000,
        "bonus_buy": 1_000_000,
        "super_free_spins": 1_000_000,
    }
    create_books(
        gamestate,
        config,
        rounds,
        50_000,  # batch_size in pinned SDK 141b4e8
        10,      # threads
        True,    # compress
        False,   # profiling
    )
    generate_configs(gamestate)
    execute_all_tests(config)
