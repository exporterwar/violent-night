# VIOLENT NIGHT Math Engine

Executable Python math-engine and seeded Monte Carlo diagnostic layer for the 7×7 Cluster Pays game.

## Implemented
- Immutable rectangular grid model and position/cluster value objects.
- Deterministic connected-component detection and configurable cluster evaluation.
- Cascade/tumble resolution with injected seeded randomness.
- Base-game and Bonus Buy round simulation.
- Super Spin 1 and Super Spin 2 simulation using the approved mode costs, starting multipliers, connection-driven continuation, 512× multiplier ceiling and 50,000× cumulative round cap.
- Per-mode diagnostic reports with observed RTP, standard error, confidence interval, hit frequency, variance, max-win cap hits and feature/spin counts.
- Standard-library unit tests.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Run a diagnostic simulation

```bash
python -m violent_night.simulation --mode super_spin_1 --rounds 1000000 --seed 20261212
python -m violent_night.simulation --mode super_spin_2 --rounds 1000000 --seed 20261213
```

The current symbol weights, paytable and several feature rules remain provisional. Monte Carlo output is diagnostic only: it does not certify 96.5% RTP, max-win probability, volatility acceptance or Stake Engine compatibility. The Super Spin loop is integrated with the current board generator and cascade resolver, but must be reviewed against the final approved game specification before release. Stake Engine SDK execution, outcome-book generation, RGS staging and Studio upload have not yet been completed.
