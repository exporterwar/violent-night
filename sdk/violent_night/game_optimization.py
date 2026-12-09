"""VIOLENT NIGHT per-mode optimization configuration.

Do not copy the template game's RTP splits or search parameters. Optimization
conditions must be populated only after mode-specific simulation diagnostics
and the final math distribution targets are approved.
"""


class OptimizationSetup:
    def __init__(self, game_config):
        self.game_config = game_config
        raise NotImplementedError(
            "VIOLENT NIGHT optimization targets are not calibrated; "
            "do not run LUT optimization or publish outcomes yet."
        )
