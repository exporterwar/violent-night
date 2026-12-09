"""Entry point for the pinned Stake Engine Math SDK.

Run from the Math SDK repository root after copying this directory to
games/violent_night/. Reels must exist in games/violent_night/reels/.

This currently generates diagnostic books and runs the SDK format checks.
It deliberately does not claim RTP optimization: an optimization setup and
reviewed per-mode criteria must be added before these files are publishable.
"""
from gamestate import GameState
from game_config import GameConfig
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs
from utils.rgs_verification import execute_all_tests


if __name__ == "__main__":
    config = GameConfig()
    gamestate = GameState(config)
    rounds = {"base": 10_000_000, "bonus_buy": 1_000_000}
    create_books(
        gamestate,
        config,
        rounds,
        batching_size=50_000,
        threads=10,
        compress=True,
        profiling=False,
    )
    generate_configs(gamestate)
    execute_all_tests(config)
