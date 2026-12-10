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


def _validate_hit_rate_fences(mode_name: str, conditions: dict, mode_cost: float) -> None:
    """Validate SDK hit-rate inputs as reciprocal odds ("1 in X").

    The pinned Rust SDK adds 1 / hr to total probability. Exactly one
    criterion may use "x"; the SDK assigns it the remaining probability,
    encoded as hr = 1 / remaining_probability. A fence specified by RTP and
    average win derives hr = average_win / (RTP * mode_cost).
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
            if average_win is None or rtp is None or average_win <= 0 or rtp <= 0:
                raise ValueError(
                    f"{mode_name}/{criterion}: provide hr or positive av_win and rtp"
                )
            hit_rate = float(average_win) / (float(rtp) * float(mode_cost))
        if not isinstance(hit_rate, (int, float)) or hit_rate <= 0:
            raise ValueError(
                f"{mode_name}/{criterion}: SDK hr must be positive reciprocal odds (1 in X), "
                f"got {hit_rate!r}"
            )
        known_probability += 1.0 / float(hit_rate)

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
                    # SDK hr is reciprocal odds (1 in X), not probability.
                    # The latest 10k Base diagnostic (seed 20261210) triggered
                    # 209 Natural Bonuses: frequency 2.09%, or 1 in 47.8469.
                    "freegame": ConstructConditions(
                        rtp=0.814,
                        hr=1.0 / 0.0209,
                        search_conditions={"symbol": "scatter"},
                    ).return_dict(),
                    # The same diagnostic hit 59.27%; hence 40.73% zero-return
                    # rounds, encoded as reciprocal odds (1 in 2.4554).
                    "0": ConstructConditions(
                        rtp=0.0,
                        av_win=0.0,
                        hr=1.0 / 0.4073,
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
            mode_cost = next(
                bet_mode.get_cost()
                for bet_mode in self.game_config.bet_modes
                if bet_mode.get_name() == mode_name
            )
            _validate_hit_rate_fences(
                mode_name, mode_config["conditions"], mode_cost
            )
        verify_optimization_input(self.game_config, self.game_config.opt_params)
