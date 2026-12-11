"""VIOLENT NIGHT Stake Engine Math SDK configuration.

This is an integration scaffold pinned to the SDK revision documented in
docs/STAKE_ENGINE_OUTCOME_PIPELINE.md. All reel strips and pay values here are
explicitly provisional; they are not calibrated or approved for publishing.
"""
import os

from src.config.config import Config, BetMode
from src.config.distributions import Distribution


class MultiBatchSafeBetMode(BetMode):
    """Keep SDK force-key storage mutable across repeated simulation batches.

    The pinned SDK converts _force_keys to a tuple after each batch, but its
    multi-batch runner appends new keys in the next batch. Retain a sorted,
    de-duplicated list so repeated batches remain valid.
    """

    def lock_force_keys(self) -> None:
        self._force_keys = sorted(set(self._force_keys))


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
        self.rtp = 0.965  # Per-mode target midpoint; not achieved until weighted LUT verification.
        self.construct_paths()

        self.num_reels = 7
        self.num_rows = [7] * self.num_reels

        # Provisional paytable copied from math/src/violent_night/rules.py.
        # This is a development parity step, not a calibrated or approved paytable.
        tier_table = {
            "A": [(5,.20),(6,.30),(7,.5),(8,.7),(9,.90),(10,1.20),(12,1.80),(15,2.80),(20,5),(25,8),(30,12),(35,18),(40,28),(49,50)],
            "K": [(5,.3),(6,.4),(7,.6),(8,.8),(9,1),(10,1.4),(12,2.1),(15,3.2),(20,6),(25,9.5),(30,15),(35,22),(40,34),(49,60)],
            "Q": [(5,.30),(6,.5),(7,.7),(8,.90),(9,1.2),(10,1.6),(12,2.4),(15,3.8),(20,7),(25,11),(30,17),(35,26),(40,40),(49,75)],
            "J": [(5,.4),(6,.50),(7,.8),(8,1),(9,1.4),(10,1.9),(12,2.8),(15,4.4),(20,8),(25,13),(30,20),(35,30),(40,48),(49,90)],
            "MASK": [(5,.5),(6,.7),(7,1.0),(8,1.3),(9,1.8),(10,2.4),(12,3.6),(15,5.5),(20,10),(25,16),(30,25),(35,38),(40,60),(49,120)],
            "RAVEN": [(5,.60),(6,.9),(7,1.2),(8,1.7),(9,2.3),(10,3),(12,4.5),(15,7),(20,13),(25,21),(30,32),(35,50),(40,80),(49,160)],
            # UNAPPROVED PLACEHOLDER ONLY. The owner-approved ruleset does not
            # define numeric SKULL tiers. This 2x-RAVEN table must not be used
            # for calibrated simulations, LUT generation, or publishing.
            "SKULL": [(5,1.20),(6,1.8),(7,2.4),(8,3.4),(9,4.6),(10,6),(12,9),(15,14),(20,26),(25,42),(30,64),(35,100),(40,160),(49,320)],
        }
        pay_group = {}
        for symbol, tiers in tier_table.items():
            for index, (minimum, payout) in enumerate(tiers):
                maximum = tiers[index + 1][0] - 1 if index + 1 < len(tiers) else 49
                pay_group[((minimum, maximum), symbol)] = payout
        self.paytable = self.convert_range_table(pay_group)

        self.include_padding = True
        self.special_symbols = {"wild": [], "scatter": ["S"]}

        # These mappings support SDK-level forced distribution construction.
        # Runtime trigger evaluation is overridden by GameState/GameExecutables,
        # which count unique Scatter objects across the full spin/cascade chain.
        # Keep forceable counts within the seven available reels. The quotas
        # and forced distributions are provisional, not calibrated probabilities.
        self.freespin_triggers = {
            self.basegame_type: {count: 10 for count in range(4, 50)},
            self.freegame_type: {
                count: (5 if count >= 3 else 0)
                for count in range(3, 50)
            },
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

        # Base, Regular Bonus Buy (50x) and Super Free Spins (100x).
        # Bonus Chaser is deferred to V2 and excluded from all V1 paid modes.
        self.bet_modes = [
            MultiBatchSafeBetMode(
                name="base",
                cost=1.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=True,
                is_buybonus=False,
                distributions=[
                    Distribution(
                        criteria="wincap",
                        quota=0.001,
                        win_criteria=self.wincap,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "scatter_triggers": {4: 1, 5: 2, 6: 3, 7: 4},
                            "force_wincap": True,
                            "force_freegame": True,
                        },
                    ),
                    Distribution(
                        criteria="freegame",
                        quota=0.10,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "scatter_triggers": {4: 1, 5: 2, 6: 3, 7: 4},
                            "force_wincap": False,
                            "force_freegame": True,
                        },
                    ),
                    Distribution(
                        criteria="0",
                        quota=0.40,
                        win_criteria=0.0,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "force_wincap": False,
                            "force_freegame": False,
                        },
                    ),
                    Distribution(
                        criteria="basegame",
                        quota=0.499,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                # The SDK retains the active criteria during Free Spins.
                                self.freegame_type: {"FR0": 1},
                            },
                            "force_wincap": False,
                            "force_freegame": False,
                        },
                    ),
                ],
            ),
            MultiBatchSafeBetMode(
                name="bonus_buy",
                cost=50.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    Distribution(
                        criteria="freegame",
                        quota=1.0,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "scatter_triggers": {4: 1, 5: 2, 6: 3, 7: 4},
                            "force_wincap": False,
                            "force_freegame": True,
                        },
                    )
                ],
            ),
            MultiBatchSafeBetMode(
                name="super_free_spins",
                cost=100.0,
                rtp=self.rtp,
                max_win=self.wincap,
                auto_close_disabled=False,
                is_feature=False,
                is_buybonus=True,
                distributions=[
                    Distribution(
                        criteria="freegame",
                        quota=1.0,
                        conditions={
                            "reel_weights": {
                                self.basegame_type: {"BR0": 1},
                                self.freegame_type: {"FR0": 1},
                            },
                            "scatter_triggers": {4: 1},
                            "force_wincap": False,
                            "force_freegame": True,
                        },
                    )
                ],
            ),
        ]
