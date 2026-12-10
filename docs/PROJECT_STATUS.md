# VIOLENT NIGHT — Project Status

Last updated: 2026-12-10

The authoritative gameplay specification is [OWNER_APPROVED_RULESET.md](OWNER_APPROVED_RULESET.md). It takes precedence over all older provisional notes.

## Approved product rules

- 7×7 Cluster Pays; minimum cluster 5; orthogonal adjacency only.
- Exactly 8 symbol types: A, K, Q, J, MASK, RAVEN, WILD, SCATTER. There is no Chaser symbol.
- Wild substitutes for six paying symbols, never Scatter; each Wild can be used in at most one winning cluster per board evaluation.
- Evaluate all winning clusters on a board, remove winning positions simultaneously, apply gravity/refill, and cascade until no wins remain. No arbitrary cascade cap.
- Natural Bonus: 4+ unique Scatters accumulated across one Base Game spin's initial board and cascades → exactly 10 Free Spins. Check after the complete cascade chain; reset Scatter count each new Base Game spin.
- Regular Bonus Buy: 50× base bet → 10 Free Spins.
- Super Free Spins Bonus Buy: 100× base bet → 10 Free Spins.
- Free Spins retrigger: exactly 3 or exactly 4 unique Scatters across one Free Spin and its cascades → +5 Free Spins, maximum 3 retriggers per Bonus round.
- Scatter positions remain on the board through cascades and retrigger processing; they are not removed by the retrigger.
- Natural and Regular Bonus Buy: first winning connection pays 1×; second pays 2×; subsequent connections double to 512×; retrigger resets to 1×.
- Super Free Spins: starts at 2×; first winning connection pays 2×; subsequent connections double to 512×; multiplier carries across retriggers.
- Bonus Chaser: 4× purchase, no symbol, fresh 7×7 board, first winning connection is activation-only; second pays 2×; subsequent connections double to 512×. It persists until player disable or its 10,000× Chaser payout cap. Settle the pending cascade before disable. Natural Bonus interrupts Chaser.
- Overall max win: 50,000× base bet. RTP target: 96.5%, not certified.

## Implementation and validation status

| Area | Status |
|---|---|
| Authoritative approved rules document | Complete |
| Python diagnostic engine: grid, clusters, Wild allocation, cascades, bonus/retrigger state, paid modes and settlement | Implemented |
| Python math unit tests | PASS in Actions #116 (commit cce3ee0): 70 tests, including the Scatter-persistence regression |
| Python retrigger Scatter lifecycle defect | Fixed: retrigger Scatters remain on the final board; no extra tumble/refill is performed for retrigger processing |
| Canonical Stake Math SDK adapter | Implemented as a candidate for Base, Regular Bonus Buy and Super Free Spins; Chaser excluded |
| Pinned Stake SDK runtime smoke tests | PASS in Actions #120 at code baseline 5c888d1; real Base, Bonus Buy and Super Free Spins rounds executed |
| SDK adapter unit tests and source/asset checks | PASS in Actions #120 |
| Natural/Regular 1× first connection and Super Free Spins 2× first connection | Implemented and covered by adapter tests |
| Cascade-wide unique Scatter tracking and retrigger logic in SDK adapter | Implemented; full generated-book/event parity remains pending |
| Bonus Chaser static-book/player-stop representation | BLOCKED; player-controlled stop semantics are not verified against RGS |
| Diagnostic simulation reports | NOT VERIFIED; latest attempt #86 was cancelled and produced no report artifacts |
| Paytable, symbol weights and reel distributions | Provisional; not calibrated |
| Per-mode RTP calibration and 96.5% validation | Pending |
| index.json, per-mode LUTs and JSONL/Zstandard outcome books | Not generated; run.py gate remains False |
| Full Web SDK app fork/build and generated-book event playback | Pending |
| Provider/Studio bet-mode key confirmation | Pending |
| RGS staging, reconnect/replay and interrupted-round recovery | Not performed |
| Artwork, symbol mapping and final presentation | Pending |
| Studio upload/acceptance | Not performed |

## Important math caveats

- Existing paytable values, symbol weights, reel strips and SDK distribution quotas are provisional calibration inputs only.
- Python Monte Carlo is diagnostic; it does not prove final discrete-book RTP or rare-event probability.
- The SDK runtime smoke test proves that the adapter can instantiate and execute representative rounds. It does not prove complete event playback, final book/LUT correctness, RTP, RGS compatibility or Studio acceptance.
- Do not merge to main or claim production readiness until all release gates pass with reproducible evidence.

## Next execution order

1. Complete deterministic diagnostic simulations and inspect per-mode RTP, volatility, hit frequency, feature frequency and max-win behavior.
2. Reconcile simulation methodology with the approved paid-mode costs and feature lifecycle.
3. Calibrate each mode independently; retain the 96.5% figure as a target until measured.
4. Complete SDK parity and Web SDK event playback using the pinned source revisions.
5. Resolve the Chaser player-stop contract with the provider/RGS before including it as a production paid mode.
6. Generate and verify index.json, LUT CSVs and outcome books only after the parity/calibration gate is satisfied.
7. Run authorized RGS staging, reconnect/recovery and Studio validation.
