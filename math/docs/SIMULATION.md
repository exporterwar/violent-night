# Paid-mode Monte Carlo diagnostics

Run from the `math` directory after installing the package:

```bash
python -m violent_night.simulation --mode base --rounds 10000000 --seed 20261210
python -m violent_night.simulation --mode bonus_buy --rounds 1000000 --seed 20261211
python -m violent_night.simulation --mode super_free_spins --rounds 1000000 --seed 20261212
```

Legacy Super Spin 1/2 diagnostic helpers remain separate and are not aliases for Super Free Spins. Bonus Chaser is not currently simulated as a finite paid mode because its approved stop action is player-controlled.

The report includes mode cost, total wager/return, observed RTP, confidence interval, hit frequency, variance, maximum round win, cap hits, Free Spins and cascade counts. RTP denominator is the actual paid-mode cost.

## Approved mode treatment

- Base: 1× paid spin; 4+ unique Scatters across the initial board and all cascades awards 10 Free Spins after the cascade chain.
- Regular Bonus Buy: 50× cost; direct 10 Free Spins; starts at 1×; first connection pays 1×, second pays 2×, then doubles to 512×.
- Super Free Spins: 100× cost; direct 10 Free Spins; starts at 2× and first connection pays 2×, then doubles to 512×.
- Free Spins retrigger: exactly 3 or 4 unique Scatters across one Free Spin and all cascades awards +5 spins, maximum 3 retriggers. Scatter positions remain on the board through retrigger processing and are not removed by the retrigger.

## Limitations

This simulator is diagnostic, not certified math. Symbol weights and paytable values are provisional. It does not prove final discrete-book RTP, exact rare-event probability, SDK parity or Studio acceptance. Production RTP and max-win probability must be calculated from final weighted books/LUTs and verified by the official format checks.
