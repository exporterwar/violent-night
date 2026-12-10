# VIOLENT NIGHT Math Engine

Python diagnostic engine for the owner-approved 7×7 Cluster Pays game. The complete rules are in [docs/OWNER_APPROVED_RULESET.md](../docs/OWNER_APPROVED_RULESET.md).

## Implemented

- Exactly eight symbols; no Chaser symbol.
- 7×7 cluster evaluation with 5+ orthogonal wins and single-use Wild assignment.
- Simultaneous win removal, gravity/refill and unlimited cascade loop (no arbitrary product cascade cap).
- Unique Scatter accounting across the initial board and new cascade refills.
- Natural Bonus threshold and exact Free Spins retrigger state.
- Free Spin retrigger Scatters remain on the final board; retrigger processing does not clear or tumble them.
- Natural/Regular Bonus connection progression starts with a 1× first connection; Super Free Spins starts at 2×.
- Chaser payout-state diagnostics, separate from the SDK upload modes.
- Paid-mode cost accounting for Base, Regular Bonus Buy and Super Free Spins.

## Validation status

The Math Engine Tests workflow passed 70 tests in Actions #116, including regression coverage for Scatter persistence through Free Spin retrigger processing. A later math diagnostics update adds payout quantiles and target-attainability fields; the expanded current suite and updated reports are being revalidated.

The pinned Stake SDK runtime validation passed again in Actions #128. The paytable and symbol weights remain provisional and are not RTP-calibrated.

The seeded simulation workflow runs the three approved modes (Base, Regular Bonus Buy and Super Free Spins). Reports include observed RTP/confidence intervals, payout quantiles, fraction below cost, fraction at or below the target return, feature-entry/base/free-spin return components, and feature frequency. These are diagnostic Monte Carlo metrics, not certified RTP or exact rare-event probability.

The canonical Stake Engine adapter is in `../stake-upload/math-sdk/games/violent_night/`. Full generated-book parity, complete Web SDK event playback, per-mode RTP calibration, RGS staging and Studio upload remain pending. Chaser's player-controlled stop remains a technical blocker for static precomputed books.
