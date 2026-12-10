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
- BR0/FR0 now each contain 95 stops per reel with the owner-approved provisional counts: A10, K12, Q14, J16, MASK18, RAVEN20, WILD3 and SCATTER2. These are starting weights, not calibrated probabilities.
- Paid-mode cost accounting for Base, Regular Bonus Buy and Super Free Spins.

## Validation status

- Before the provisional reel-weight reconciliation, Math Engine Tests Actions #167 passed 89 tests; Stake Engine SDK Runtime Actions #204 passed 43 tests, including actual Base, Bonus Buy and Super Free Spins SDK rounds.
- The same pre-reconciliation diagnostic run Actions #140 passed 10,000 Base rounds and 2,500 rounds each for Regular Bonus Buy and Super Free Spins.
- The 95-stop RAVEN20 reel update is now committed. Re-run Math Engine Tests, deterministic diagnostics and pinned SDK runtime checks against the updated strips before treating this distribution revision as validated.
- These are raw unweighted reel Monte Carlo diagnostics, not final weighted-book RTP. Reports include confidence intervals, payout quantiles, target-threshold fractions, and Base Game / entry-board / Free Spin return breakdowns. The pinned SDK's integer LUT optimizer has not yet been executed.
- Full generated-book parity, weighted 96.5% RTP validation, complete Web SDK event playback, RGS staging and Studio upload remain pending.

The paytable and BR0/FR0 distributions remain provisional. Do not claim RTP certification or bypass the SDK_RULES_PARITY_VERIFIED = False generation gate.
