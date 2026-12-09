"""VIOLENT NIGHT Stake Engine Math SDK configuration.

This is an integration scaffold pinned to the SDK revision documented in
docs/STAKE_ENGINE_OUTCOME_PIPELINE.md. All reel strips and pay values here are
explicitly provisional; they are not calibrated or approved for publishing.
"""
import os

from src.config.config import Config
from src.config.betmode import BetMode
from src.config.distributions import Distribution


class GameConfig(Config):
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        super().__init__()
        self.game_id = "violent_night"
        self.provider_number = 0  # Replace with the Studio-assigned provider number.
        self.working_name = "VIOLENT NIGHT"
        self.wincap = 50000.0
        self.win_type = "cluster"
        self.rtp = 0.96  # Target only; SDK LUT optimization must verify achieved RTP.
        self.construct_paths()

        self.num_reels = 7
        self.num_rows = [7] * self.num_reels

        # Provisional values copied from the current project math rules.
        # Do not publish before the complete paytable and distributions are calibrated.
        symbol_ranges = {
            "A": ((5, 5), 0.20),
            "K": ((5, 5), 0.18),
            "Q": ((5, 5), 0.16),
            "J": ((5, 5), 0.14),
            "MASK": ((5, 5), 0.12),
            "RAVEN": ((5, 5), 0.10),
        }
        pay_group = {(span, symbol): payout for symbol, (span, payout) in symbol_ranges.items()}
        self.paytable = self.convert_range_table(pay_group)

        self.include_padding = True
        self.special_symbols = {"wild": ["W"], "scatter": ["S"], "chaser": ["C"]}
        self.freespin_triggers = {
            self.basegame_type: {4: 10, 6: 15},
            self.freegame_type: {3: 5},
        }
        self.anticipation_triggers = {
            self.basegame_type: 3,
            self.freegame_type: 2,
        }
        self.maximum_board_mult = 512

        self.reels = {
            "BR0": self.read_reels_csv(os.path.join(self.reels_path, "BR0.csv")),
            "FR0": self.read_reels_csv(os.path.join(self.reels_path, "FR0.csv")),
        }

        # Only Base and Bonus Buy have currently specified paid costs.
        # Super Spin paid costs remain intentionally absent.
        self.bet_modes = [
            BetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    Distribution(
                        criteria="basegame",
                        quota=1.0,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "force_wincap": False,
                            "force_freegame": False,
                        },
                    )
                ],
            ),
            BetMode(
                name="bonus_buy",
                cost=100.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=True,
                distributions=[
                    Distribution(
                        criteria="freegame",
                        quota=1.0,
                        conditions={
                            "reel_weights": {self.freegame_type: {"FR0": 1}},
                            "force_wincap": False,
                            "force_freegame": True,
                        },
                    )
                ],
            ),
        ]
