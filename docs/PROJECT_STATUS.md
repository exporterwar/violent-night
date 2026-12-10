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
| Python math unit tests | PASS: Actions #116 passed 70 tests; latest Actions #142 passed the complete current suite (82 tests) |
| Python retrigger Scatter lifecycle defect | Fixed: retrigger Scatters remain on the final board; no extra tumble/refill is performed for retrigger processing |
| Canonical Stake Math SDK adapter | Implemented as a candidate for Base, Regular Bonus Buy and Super Free Spins; Chaser excluded |
| Pinned Stake SDK runtime compatibility | PASS in Actions #120 and #128; real Base, Bonus Buy and Super Free Spins rounds executed |
| SDK adapter unit tests and source/asset checks | PASS in Actions #128 |
| Natural/Regular 1× first connection and Super Free Spins 2× first connection | Implemented and covered by adapter tests |
| Cascade-wide unique Scatter tracking and retrigger logic in SDK adapter | Implemented; full generated-book/event parity remains pending |
| Base diagnostic simulation | PASS as a run; observed RTP 2,220.77% on provisional math (10,000 rounds) |
| Super Free Spins diagnostic | PASS as a run; observed RTP 2,839.78% on provisional math (2,500 rounds) |
| Regular Bonus Buy diagnostic | Rerun in progress; report not yet inspected |
| Per-mode RTP calibration | BLOCKED: completed diagnostic modes are far above 96.5% target |
| Bonus Chaser static-book/player-stop representation | BLOCKED; player-controlled stop semantics are not verified against RGS |
| Paytable, symbol weights and reel distributions | Provisional; not calibrated |
| index.json, per-mode LUTs and JSONL/Zstandard outcome books | Not generated; run.py gate remains False |
| Full Web SDK app fork/build and generated-book event playback | Pending |
| Provider/Studio bet-mode key confirmation | Pending |
| RGS staging, reconnect/replay and interrupted-round recovery | Not performed |
| Artwork, symbol mapping and final presentation | Pending |
| Studio upload/acceptance | Not performed |

## Important math caveats

- Base diagnostic (seed 20261210, 10,000 rounds): 2,220.77% observed RTP, 58.93% hit frequency, 187 Natural Bonus triggers, 2,935 Free Spins; Free Spins contributed 214,789.55× total return.
- Super Free Spins diagnostic (seed 20261212, 2,500 rounds): 2,839.78% observed RTP, 100% hit frequency, 38,665 Free Spins; total return 7,099,452.85× against 250,000× total wager.
- These are seeded Monte Carlo diagnostics using provisional paytable/reel inputs. They are a major calibration warning, not certified RTP or proof of final discrete-book performance.
- Preserve approved multiplier progression. Audit simulator/SDK parity and calibrate provisional paytable, reels and symbol weights rather than silently changing approved gameplay.
- The SDK runtime smoke test does not prove complete event playback, final book/LUT correctness, RTP, RGS compatibility or Studio acceptance.
- Do not generate production books/LUTs while `SDK_RULES_PARITY_VERIFIED = False`.

## Next execution order

1. Complete and inspect the Regular Bonus Buy diagnostic.
2. Audit simulation methodology and exact SDK parity for entry-board payouts, per-connection multiplier progression, retrigger carry/reset and cumulative caps.
3. Diagnose the high RTP and calibrate provisional distributions/paytable independently for each paid mode.
4. Rerun seeded diagnostics with sufficient sample sizes and inspect RTP, confidence intervals, volatility, hit/feature frequency and max-win behavior.
5. Complete SDK parity and Web SDK event playback using pinned source revisions.
6. Resolve the Chaser player-stop contract with provider/RGS.
7. Generate and verify books/LUTs only after the parity/calibration gate is satisfied.
8. Run authorized RGS staging, reconnect/recovery and Studio validation.
