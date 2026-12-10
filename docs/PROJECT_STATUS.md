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
| Python math unit tests | PASS: Actions #116 passed 70 tests; latest Actions #146 passed all 82 tests |
| Python retrigger Scatter lifecycle defect | Fixed: retrigger Scatters remain on the final board; no extra tumble/refill is performed for retrigger processing |
| Canonical Stake Math SDK adapter | Implemented as a candidate for Base, Regular Bonus Buy and Super Free Spins; Chaser excluded |
| Pinned Stake SDK runtime compatibility | PASS in Actions #120 and #128; real Base, Bonus Buy and Super Free Spins rounds executed |
| SDK adapter unit tests and source/asset checks | PASS in Actions #128 |
| Natural/Regular 1× first connection and Super Free Spins 2× first connection | Implemented and covered by adapter tests |
| Cascade-wide unique Scatter tracking and retrigger logic in SDK adapter | Implemented; full generated-book/event parity remains pending |
| Expanded diagnostic simulations | PASS: Actions #119, all three modes; artifacts uploaded |
| Base diagnostic | 2,220.77% observed RTP; 70.95% of sampled rounds at/below 0.965× target return |
| Regular Bonus Buy diagnostic | 2,343.88% observed RTP; 10.00% of sampled rounds at/below 48.25× target return |
| Super Free Spins diagnostic | 2,839.78% observed RTP; 7.92% of sampled rounds at/below 96.5× target return |
| Per-mode weighted-LUT feasibility | Not proven; raw sample fractions do not prove exact integer LUT/optimizer feasibility |
| Bonus Chaser static-book/player-stop representation | BLOCKED; player-controlled stop semantics are not verified against RGS |
| Paytable, symbol weights and reel distributions | Provisional; not calibrated |
| index.json, per-mode LUTs and JSONL/Zstandard outcome books | Not generated; run.py gate remains False |
| Full Web SDK app fork/build and generated-book event playback | Pending |
| Provider/Studio bet-mode key confirmation | Pending |
| RGS staging, reconnect/replay and interrupted-round recovery | Not performed |
| Artwork, symbol mapping and final presentation | Pending |
| Studio upload/acceptance | Not performed |

## Expanded diagnostic findings

The latest seeded simulation workflow (Actions #119) passed all three modes. The report includes payout quantiles and target-threshold fractions:

| Mode | Rounds | Observed RTP | P05 | P50 | P95 | Fraction at/below target |
|---|---:|---:|---:|---:|---:|---:|
| Base | 10,000 | 2,220.77% | 0× | 0.45× | 3× | 70.95% |
| Regular Bonus Buy | 2,500 | 2,343.88% | 21.095× | 737.625× | 3,578.5125× | 10.00% |
| Super Free Spins | 2,500 | 2,839.78% | 54.7725× | 2,276.525× | 7,662.955× | 7.92% |

All three raw means are far above the 96.5% target, but sampled low-payout outcomes exist. That makes weighted-book feasibility a necessary next investigation. The target-threshold fraction alone does not prove that the pinned SDK can construct a valid integer LUT distribution. Preserve approved multiplier rules; verify optimizer feasibility before changing provisional paytable/reels/weights.

## Important math caveats

- Existing paytable values, symbol weights, reel strips and SDK distribution quotas are provisional calibration inputs only.
- Python Monte Carlo does not prove final discrete-book RTP or rare-event probability.
- The SDK runtime smoke test does not prove complete event playback, final book/LUT correctness, RTP, RGS compatibility or Studio acceptance.
- Do not generate production books/LUTs while `SDK_RULES_PARITY_VERIFIED = False`.

## Next execution order

1. Audit simulator-to-SDK parity for entry-board payouts, per-connection multiplier progression, cross-spin carry, retrigger reset/carry and cumulative cap accounting.
2. Inspect the pinned Math SDK weighted-book optimizer, quotas and integer LUT constraints against the sampled outcome distributions.
3. Determine whether each paid mode can meet 96.5% through valid weighting without changing approved mechanics.
4. If necessary, calibrate provisional paytable, reels and symbol weights, then rerun larger seeded diagnostics.
5. Complete SDK parity and Web SDK event playback using pinned source revisions.
6. Resolve the Chaser player-stop contract with provider/RGS.
7. Generate and verify books/LUTs only after the parity/calibration gate is satisfied.
8. Run authorized RGS staging, reconnect/recovery and Studio validation.
