# Paid-mode entry models

- **Bonus Buy:** a separate 100× paid mode. It enters the standard bonus directly without requiring a Scatter trigger. Its provisional award is the configured standard bonus-spin count and its starting multiplier is 2×.
- **Super Spin 1:** costs **250× base bet** and starts with a **32× game multiplier**.
- **Super Spin 2:** costs **1,000× base bet** and starts with a **128× game multiplier**.

The purchase price is the RTP denominator for that paid mode; the starting multiplier is a separate game mechanic. Neither Super Spin is assumed to enter the standard Bonus state.

Both Super Spins apply the current multiplier across the full 7×7 grid. Super Spin 1 starts at 32×; Super Spin 2 starts at 128×. A spin consists of one generated 7×7 board and its complete cascade resolution. The current multiplier applies to all winning cascade connections on that board; if the spin has one or more winning connections, the multiplier doubles once for the next spin. If no winning connection occurs, the sequence ends. The multiplier is capped at 512× and remains at 512× for subsequent winning spins. The sequence also ends immediately when cumulative awarded winnings reach the 50,000× max-win cap.

The Monte Carlo engine now runs both Super Spin modes using the repository's current weighted board generator, cluster evaluator, cascade resolver and round-cap settlement. Reports include total Super Spin spins played. These are diagnostic simulations only: the symbol weights, paytable and broader game math are still provisional and have not been RTP-calibrated or certified. Bonus Buy spin count and bonus feature rules also remain provisional.
