"""VIOLENT NIGHT per-mode optimization configuration.

Stake Engine selects pre-generated outcomes using the weighted lookup table.
The Rust optimizer adjusts outcome weights; reel-symbol counts are not the
RTP calibration mechanism. RTP shares and Base hit-rate fences below are
provisional inputs from a 10k diagnostic only, not final math. Optimizer
parameters still require criterion-level book analysis. Publishing is blocked.
"""
from optimization_program.optimization_config import (
    ConstructConditions,
    ConstructParameters,
    ConstructScaling,
    verify_optimization_input,
)


def _validate_hit_rate_fences(mode_name: str, conditions: dict) -> None:
    """Validate SDK hit-rate inputs as probabilities, not reciprocal odds.

    Stake's optimizer expects hit rates in [0, 1] and all criteria to sum to
    one. Exactly one criterion may use "x" for the remaining probability.
    For a fence specified by RTP and average win, derive its hit rate as
    RTP / average_win.
    """
    remainder_count = 0
    known_probability = 0.0
    for criterion, item in conditions.items():
        hit_rate = item.get("hr")
        if hit_rate == "x":
            remainder_count += 1
            continue
        if hit_rate is None:
            average_win = item.get("av_win")
            rtp = item.get("rtp")
            if average_win is None or rtp is None or average_win <= 0:
                raise ValueError(
                    f"{mode_name}/{criterion}: provide hr or both positive av_win and rtp"
                )
            hit_rate = float(rtp) / float(average_win)
        if not isinstance(hit_rate, (int, float)) or not 0.0 <= hit_rate <= 1.0:
            raise ValueError(
                f"{mode_name}/{criterion}: hit rate must be a probability in [0, 1], "
                f"got {hit_rate!r}"
            )
        known_probability += float(hit_rate)

    if remainder_count != 1:
        raise ValueError(
            f"{mode_name}: exactly one hr='x' remainder fence is required"
        )
    if known_probability > 1.0 + 1e-12:
        raise ValueError(
            f"{mode_name}: explicit hit rates sum to {known_probability:.12f}, above 1"
        )


def _parameters() -> dict:
    """Provisional search settings; review every parameter before optimizer execution.

    The broad mean-to-median interval is selected to avoid excluding the
    current aggregate pilot ratios. The remaining search counts, pmb_rtp,
    simulation trials, test spins/weights and score type are still initial
    template-derived placeholders, not validated VIOLENT NIGHT settings.
    """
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
                    # The latest 10k Base diagnostic (seed 20261210) triggered
                    # 209 Natural Bonuses: observed feature-entry frequency 2.09%.
                    # This is a provisional frequency estimate, not a final target.
                    "freegame": ConstructConditions(
                        rtp=0.814,
                        hr=0.0209,
                        search_conditions={"symbol": "scatter"},
                    ).return_dict(),
                    # The same diagnostic hit 59.27%; hence 40.73% zero-return
                    # rounds. Encode the probability, never its reciprocal odds.
                    "0": ConstructConditions(
                        rtp=0.0,
                        av_win=0.0,
                        hr=0.4073,
                        search_conditions=0,
                    ).return_dict(),
                    # Exactly one "x" fence is permitted: it fills the remaining
                    # probability mass after all explicitly rated fences.
                    "basegame": ConstructConditions(
                        rtp=0.150,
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
        for mode_name, mode_config in self.game_config.opt_params.items():
            _validate_hit_rate_fences(mode_name, mode_config["conditions"])
        verify_optimization_input(self.game_config, self.game_config.opt_params)
