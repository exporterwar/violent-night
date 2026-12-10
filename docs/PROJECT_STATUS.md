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
| Python math unit tests | PASS: Actions #116 passed 70 tests; latest Actions #142 passed the current complete suite (82 tests) |
| Python retrigger Scatter lifecycle defect | Fixed: retrigger Scatters remain on the final board; no extra tumble/refill is performed for retrigger processing |
| Canonical Stake Math SDK adapter | Implemented as a candidate for Base, Regular Bonus Buy and Super Free Spins; Chaser excluded |
| Pinned Stake SDK runtime compatibility | PASS in Actions #120 and #128; real Base, Bonus Buy and Super Free Spins rounds executed |
| SDK adapter unit tests and source/asset checks | PASS in Actions #128 |
| Natural/Regular 1× first connection and Super Free Spins 2× first connection | Implemented and covered by adapter tests |
| Cascade-wide unique Scatter tracking and retrigger logic in SDK adapter | Implemented; full generated-book/event parity remains pending |
| Base diagnostic simulation | PASS as a run; observed RTP 2,220.77% (10,000 rounds) |
| Regular Bonus Buy diagnostic | PASS as a run; observed RTP 2,343.88% (2,500 rounds) |
| Super Free Spins diagnostic | PASS as a run; observed RTP 2,839.78% (2,500 rounds) |
| Per-mode RTP calibration | BLOCKED: all three modes are materially above the 96.5% target |
| Bonus Chaser static-book/player-stop representation | BLOCKED; player-controlled stop semantics are not verified against RGS |
| Paytable, symbol weights and reel distributions | Provisional; not calibrated |
| index.json, per-mode LUTs and JSONL/Zstandard outcome books | Not generated; run.py gate remains False |
| Full Web SDK app fork/build and generated-book event playback | Pending |
| Provider/Studio bet-mode key confirmation | Pending |
| RGS staging, reconnect/replay and interrupted-round recovery | Not performed |
| Artwork, symbol mapping and final presentation | Pending |
| Studio upload/acceptance | Not performed |

## Initial diagnostic findings

The complete seeded simulation workflow (Actions #115, attempt 2) passed and uploaded all three reports:

| Mode | Rounds | Observed RTP | 95% confidence interval | Hit frequency |
|---|---:|---:|---:|---:|
| Base | 10,000 | 2,220.77% | 1,784.52%–2,657.02% | 58.93% |
| Regular Bonus Buy | 2,500 | 2,343.88% | 2,246.15%–2,441.62% | 100% |
| Super Free Spins | 2,500 | 2,839.78% | 2,743.52%–2,936.04% | 100% |

All three results are far above the 96.5% target. They use provisional paytable/reel inputs and are diagnostic Monte Carlo results, not certified RTP or final discrete-book results. The multiplier progression is owner-approved and must not be silently changed to suppress the output. Audit simulator/SDK payout parity and then calibrate provisional paytable, reel strips and weights by paid mode.

## Important math caveats

- Existing paytable values, symbol weights, reel strips and SDK distribution quotas are provisional calibration inputs only.
- Python Monte Carlo does not prove final discrete-book RTP or rare-event probability.
- The SDK runtime smoke test does not prove complete event playback, final book/LUT correctness, RTP, RGS compatibility or Studio acceptance.
- Do not generate production books/LUTs while `SDK_RULES_PARITY_VERIFIED = False`.

## Next execution order

1. Audit simulator-to-SDK parity for entry-board payouts, per-connection multiplier progression, cross-spin carry, retrigger reset/carry and cumulative cap accounting.
2. Diagnose the large RTP overage without changing owner-approved gameplay rules.
3. Calibrate provisional reel strips, paytable, symbol weights and SDK distribution quotas independently per paid mode.
4. Rerun seeded diagnostics with larger samples and inspect RTP, confidence intervals, volatility, hit/feature frequency and max-win behavior.
5. Complete SDK parity and Web SDK event playback using pinned source revisions.
6. Resolve the Chaser player-stop contract with provider/RGS.
7. Generate and verify books/LUTs only after the parity/calibration gate is satisfied.
8. Run authorized RGS staging, reconnect/recovery and Studio validation.
