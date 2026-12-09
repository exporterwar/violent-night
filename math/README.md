# VIOLENT NIGHT Math Engine

Python diagnostic engine for the owner-approved 7×7 Cluster Pays game. The complete rules are in [docs/OWNER_APPROVED_RULESET.md](../docs/OWNER_APPROVED_RULESET.md).

## Implemented on feature branch

- Exactly eight symbols; no Chaser symbol.
- 7×7 cluster evaluation with 5+ orthogonal wins and single-use Wild assignment.
- Simultaneous win removal, gravity/refill and unlimited cascade loop (no arbitrary product cascade cap).
- Unique Scatter accounting across initial board and new cascade refills.
- Natural Bonus threshold and exact Free Spins retrigger state.
- Per-connection bonus multiplier progression and Chaser payout-state diagnostics.
- Paid-mode cost accounting for Base, Regular Bonus Buy and Super Free Spins.

## Validation status

Tests have been updated but must pass in CI before the Python layer is considered validated. The paytable and symbol weights are provisional and not RTP-calibrated. Monte Carlo reports are diagnostics only and do not prove the exact RTP or rare-event probability of the final discrete books.

The Stake Engine adapter is not yet fully equivalent: cascade-wide Scatter tracking and per-connection multiplier application require SDK-specific work. Chaser's player-controlled stop remains a technical blocker for static precomputed books. No books/LUTs, RGS staging or Studio upload are certified.