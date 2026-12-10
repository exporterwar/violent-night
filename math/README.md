# VIOLENT NIGHT Math Engine

Python diagnostic engine for the owner-approved 7×7 Cluster Pays game. The complete rules are in docs/OWNER_APPROVED_RULESET.md.

## Implemented

- Exactly eight symbols; no Chaser symbol.
- 7×7 cluster evaluation with 5+ orthogonal wins and single-use Wild assignment.
- Simultaneous win removal, gravity/refill and unlimited cascade loop (no arbitrary product cascade cap).
- Unique Scatter accounting across the initial board and new cascade refills.
- Natural Bonus threshold and exact Free Spins retrigger state.
- Free Spin retrigger Scatters remain on the final board; retrigger processing does not clear or tumble them.
- Natural/Regular Bonus connection progression starts with a 1× first connection; Super Free Spins starts at 2×.
- Chaser payout-state diagnostics, separate from the SDK upload modes.
- BR0/FR0 strip-backed board stops and tumble refills aligned with the pinned SDK's reel position, top-padding and prepend behavior.
- Paid-mode cost accounting for Base, Regular Bonus Buy and Super Free Spins.

## Validation status

Math Engine Tests Actions #157 passed 85 tests. The suite includes regression coverage for Scatter persistence, reel symbol-count parity, circular run/Scatter spacing, forced feature-entry boards, payout accounting and RTP/quantile reporting.

The expanded deterministic diagnostic workflow Actions #130 passed:
- Base: 10,000 rounds.
- Regular Bonus Buy: 2,500 rounds.
- Super Free Spins: 2,500 rounds.

These are raw unweighted reel Monte Carlo diagnostics, not final weighted-book RTP. Reports include confidence intervals, payout quantiles, target-threshold fractions, and Base Game / entry-board / Free Spin return breakdowns. The pinned SDK's integer LUT optimizer has not yet been executed.

The canonical Stake SDK adapter is stake-upload/math-sdk/games/violent_night/. Pinned SDK runtime Actions #167 passed actual Base, Bonus Buy and Super Free Spins rounds plus 35 adapter/optimization-configuration/cross-parity tests. Full generated-book parity, weighted 96.5% RTP validation, complete Web SDK event playback, RGS staging and Studio upload remain pending.

The paytable and BR0/FR0 distributions remain provisional. Do not claim RTP certification or bypass the SDK_RULES_PARITY_VERIFIED = False generation gate.
