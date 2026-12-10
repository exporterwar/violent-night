"""VIOLENT NIGHT per-mode optimization configuration.

The splits and fence frequencies below are provisional candidates derived from
the current seeded diagnostic sample. They are not proof of final RTP. The
pinned optimizer must validate candidate books, integer LUT weights, quotas,
volatility constraints and max-win behavior before any publish files exist.
"""
from optimization_program.optimization_config import (
    ConstructConditions,
    ConstructParameters,
    ConstructScaling,
    verify_optimization_input,
)


def _parameters() -> dict:
    """Broad initial search bounds; never copy template-game volatility values."""
    return ConstructParameters(
        num_show=1000,
        num_per_fence=5000,
        min_m2m=0.01,
        max_m2m=50.0,
        pmb_rtp=1.0,
        sim_trials=5000,
        test_spins=[100, 500, 1000],
        test_weights=[0.2, 0.3, 0.5],
        score_type="rtp",
    ).return_dict()


class OptimizationSetup:
    """Attach and validate candidate target conditions for every supported paid mode."""

    def __init__(self, game_config: object):
        self.game_config = game_config
        self.game_config.opt_params = {
            "base": {
                "conditions": {
                    # The cap fence is a fixed 50,000× outcome. Its frequency
                    # is derived by the SDK from avg_win / RTP / mode cost.
                    "wincap": ConstructConditions(
                        rtp=0.001,
                        av_win=game_config.wincap,
                        search_conditions=game_config.wincap,
                    ).return_dict(),
                    # The forced-feature fence uses the observed 1.87% Natural
                    # Bonus trigger rate from the 10k-round diagnostic pilot.
                    "freegame": ConstructConditions(
                        rtp=0.933,
                        hr=53.475935828877,
                        search_conditions={"symbol": "scatter"},
                    ).return_dict(),
                    # The zero fence uses the observed 41.07% zero-return rate.
                    "0": ConstructConditions(
                        rtp=0.0,
                        av_win=0.0,
                        hr=2.434867299732165,
                        search_conditions=0,
                    ).return_dict(),
                    # Exactly one "x" fence is permitted: it fills the remaining
                    # probability mass after all explicitly rated fences.
                    "basegame": ConstructConditions(
                        rtp=0.031,
                        hr="x",
                    ).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": _parameters(),
            },
            "bonus_buy": {
                # A single criterion may use "x" to occupy the full mode mass.
                "conditions": {
                    "freegame": ConstructConditions(
                        rtp=0.965,
                        hr="x",
                    ).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": _parameters(),
            },
            "super_free_spins": {
                "conditions": {
                    "freegame": ConstructConditions(
                        rtp=0.965,
                        hr="x",
                    ).return_dict(),
                },
                "scaling": ConstructScaling([]).return_dict(),
                "parameters": _parameters(),
            },
        }
        verify_optimization_input(self.game_config, self.game_config.opt_params)
