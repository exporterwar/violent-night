# Paid-mode Monte Carlo diagnostics

Run from the `math` directory in a complete repository checkout:

```bash
python -m violent_night.simulation --mode base --rounds 10000 --seed 20261210
python -m violent_night.simulation --mode bonus_buy --rounds 2500 --seed 20261211
python -m violent_night.simulation --mode super_free_spins --rounds 2500 --seed 20261212
```

The GitHub Actions workflow runs these three approved V1 modes independently and uploads one JSON artifact per mode. Historical Super Spin 1/2 helpers remain separate diagnostics, not aliases for Super Free Spins. Bonus Chaser is excluded because its approved stop action is player-controlled and not yet modeled as a finite static-book paid mode.

## Sampling model

- Base Game starts from an independently stopped BR0 reel on each of the seven columns. Natural Bonus is determined from unique Scatters on the initial board plus all cascade refills. Free Spins then use FR0.
- Regular Bonus Buy (50×) and Super Free Spins (100×) first reproduce the pinned SDK's forced-Scatter entry board on BR0. The requested initial Scatter count is sampled from the corresponding SDK configuration weights; the entry board's cluster wins are included in the paid round return. The ten Free Spins then use FR0.
- Every board reveals seven consecutive symbols from each reel after a uniformly selected stop. Tumble refills consume the SDK's top-padding symbol first, then walk backward through that same reel strip. Refill order matches the SDK's prepend behavior.
- Current BR0/FR0 calibration candidates preserve the per-reel symbol counts while distributing symbols across the strips: no circular same-symbol run exceeds three, and the two Scatter stops on each reel are at least seven positions apart. These are provisional anti-stacking constraints, not final calibrated distributions.
- Scatter symbols count once per unique appearance across the initial board and newly generated refills. A surviving Scatter is not counted again. Free Spin retrigger processing does not clear or tumble the Scatter positions.
- Natural/Regular Bonus connections start at 1×; Super Free Spins starts at 2×. Each winning connection advances the progression, capped at 512×. Natural/Regular retriggers reset; Super Free Spins carries the multiplier.
- RTP denominator is the actual paid-mode cost (1×, 50× or 100× base bet). The report separately records paid-feature entry-board return, Base Game return, and Free Spin return. It also reports payout quantiles (1st through 99th percentiles), the fraction of outcomes below cost, and the fraction at or below the target return threshold. These help determine whether the target RTP is attainable by weighting the sampled outcome distribution. `observed_rtp` and its confidence interval are ratios (e.g. 0.965 = 96.5%); `observed_rtp_percent`, `ci95_low_percent` and `ci95_high_percent` are explicit percentage fields.

Raw reel-simulation RTP is not the final published RTP. Stake Engine's outcome books and integer LUT weights determine the final selection distribution. Do not scale the paytable merely to force the unweighted Monte Carlo mean to 96.5%; inspect the full outcome distribution and verify that the pinned SDK optimizer can construct a valid weighted book first.

## Interpretation and limitations

This simulator mirrors the pinned SDK's reel-stop, forced-entry and tumble sampling mechanics, but it is not the final SDK book/LUT engine. The paytable and reel strips are still provisional calibration inputs. The SDK's stratified outcome books, distribution quotas and integer LUT weighting must be validated separately. Monte Carlo confidence intervals do not certify rare-event probabilities or final discrete-book RTP.

Do not calibrate production math or open the `run.py` publishing gate solely from a small pilot. First inspect the per-mode reports, compare SDK parity, and then run larger deterministic diagnostics. Final RTP, hit frequency, volatility and max-win probability must be verified from the generated weighted books and official format checks before Studio submission.
