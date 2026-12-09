# Paid-mode Monte Carlo simulation

Run from the `math` directory after `python -m pip install -e .`:

```bash
python -m violent_night.simulation --mode base --rounds 1000000 --seed 20261210
python -m violent_night.simulation --mode bonus_buy --rounds 100000 --seed 20261211
python -m violent_night.simulation --mode super_spin_1 --rounds 100000 --seed 20261212 --super-spin-1-cost 200
python -m violent_night.simulation --mode super_spin_2 --rounds 100000 --seed 20261213 --super-spin-2-cost 500
```

The simulator reports mode cost, total wager and return, observed RTP, normal-approximation 95% confidence interval, hit frequency, return variance, maximum round win, max-win cap hits, bonus trigger/spin counts and mean cascades. RTP is total return divided by the actual paid-mode cost, not the starting multiplier.

## Mode treatment

- Base: one 1x paid spin; Scatter trigger can initiate the bonus feature.
- Bonus Buy: direct entry into the standard bonus feature, charged at 100x.
- Super Spin 1/2: one board with the configured 32x/128x starting multiplier. Purchase price is a separate required CLI input.
- Bonus spins: persistent start-of-spin multiplier applies to the full cascade total; multiplier progression applies to the next spin. Chasers and Scatter retriggers are counted on the final board.

## Important limitations

This is an initial integrated engineering simulator, not certified game math. Default weights, paytable, scatter thresholds, bonus spin counts, Chaser awards and multiplier progression are provisional. The Super Spin models currently use a single multiplied base-board outcome; any distinct reel strips, special symbol distributions or additional mechanics must be specified and implemented before those mode RTPs are meaningful. The 95% interval is a normal approximation and can understate uncertainty for highly skewed slot returns; use larger runs and independent validation. Do not claim 96% RTP until every mode is calibrated against approved rules and independently reproduced.
