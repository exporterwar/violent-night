"""VIOLENT NIGHT per-mode optimization configuration.

These are initial target splits for the pinned SDK optimizer, derived from the
current deterministic diagnostic reports. They are configuration candidates,
not proof of final RTP. The optimizer must validate integer LUT weights and
all distribution constraints before any publish files are generated.
"""
from optimization_program.optimization_config import (
    ConstructConditions,
    ConstructParameters,
    ConstructScaling,
    verify_optimization_input,
)


class OptimizationSetup:
    """Attach and validate target conditions for every supported paid mode."""

    def __init__(self, game_config: object):
        self.game_config = game_config
        self.game_config.opt_params = {
            "base": {
                "conditions": {
                    "wincap": ConstructConditions(
                        rtp=0.001,
                        av_win=game_config.wincap,
                        search_conditions=game_config.wincap,
                    ).return_dict(),
                    "0": ConstructConditions(
                        rtp=0.0,
                        av_win=0.0,
                        search_conditions=0,
                    ).return_dict(),
                    "freegame": ConstructConditions(
                        rtp=0.933,
                        hr="x",
                        search_conditions={"symbol": "scatter"},
                    ).return_dict(),
                    "basegame": ConstructConditions(
                        rtp=0.031,
                        hr="x",
                    ).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": ConstructParameters(
                    num_show=1000,
                    num_per_fence=5000,
                    min_m2m=1.0,
                    max_m2m=50.0,
                    pmb_rtp=1.0,
                    sim_trials=5000,
                    test_spins=[100, 500, 1000],
                    test_weights=[0.2, 0.3, 0.5],
                    score_type="rtp",
                ).return_dict(),
            },
            "bonus_buy": {
                "conditions": {
                    "freegame": ConstructConditions(
                        rtp=0.965,
                        hr="x",
                    ).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": ConstructParameters(
                    num_show=1000,
                    num_per_fence=5000,
                    min_m2m=1.0,
                    max_m2m=50.0,
                    pmb_rtp=1.0,
                    sim_trials=5000,
                    test_spins=[100, 500, 1000],
                    test_weights=[0.2, 0.3, 0.5],
                    score_type="rtp",
                ).return_dict(),
            },
            "super_free_spins": {
                "conditions": {
                    "freegame": ConstructConditions(
                        rtp=0.965,
                        hr="x",
                    ).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": ConstructParameters(
                    num_show=1000,
                    num_per_fence=5000,
                    min_m2m=1.0,
                    max_m2m=50.0,
                    pmb_rtp=1.0,
                    sim_trials=5000,
                    test_spins=[100, 500, 1000],
                    test_weights=[0.2, 0.3, 0.5],
                    score_type="rtp",
                ).return_dict(),
            },
        }
        verify_optimization_input(self.game_config, self.game_config.opt_params)
