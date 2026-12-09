# Reproducible simulation harness

Run from the `math` directory with Python 3.12+ after installing the package:

```bash
python -m pip install -e .
python -m violent_night.simulation --spins 100000 --seed 20261210
```

The runner uses Python's seeded `random.Random`, configured symbol weights,
7x7 board generation, the current cluster evaluator and cascade resolver.
It reports observed return/wager, hit frequency, sample variance, standard
error, maximum observed win, cap hits, and mean cascades.

## Scope and limitations
- Base game only. It does not yet model paid Bonus Buy, triggered free spins,
  Super Bonus, either Super Spin, or feature purchase cost.
- It is a development diagnostic, not a final RTP certification.
- The current symbol weights and paytable are provisional and not calibrated.
- The cascade resolver currently treats paytable amounts as total-bet
  multipliers; bonus multiplier application is not yet wired.
- A statistically stable overall RTP requires the complete paid-mode mix,
  documented purchase selection, large seeded runs, confidence intervals,
  and independent review.
