# VIOLENT NIGHT — Project Status

Last updated: 2026-12-10

The owner-approved gameplay specification is [OWNER_APPROVED_RULESET.md](OWNER_APPROVED_RULESET.md), authoritative over older notes.

## Approved product rules

- 7×7 Cluster Pays; minimum cluster 5; orthogonal adjacency only.
- Exactly 8 symbol types: A, K, Q, J, MASK, RAVEN, WILD, SCATTER. No Chaser symbol.
- Wild substitutes for six paying symbols, never Scatter; each Wild can be used in at most one winning cluster per board evaluation.
- Evaluate all winning clusters on a board, remove winning positions simultaneously, apply gravity/refill, and cascade until no wins remain. No arbitrary cascade cap.
- Natural Bonus: 4+ unique Scatters accumulated across one Base Game spin's initial board and cascades → exactly 10 Free Spins. Check after the complete cascade chain; reset Scatter count each new Base Game spin.
- Regular Bonus Buy: 50× base bet → 10 Free Spins.
- Super Free Spins Bonus Buy: 100× base bet → 10 Free Spins.
- Free Spins retrigger: exactly 3 or exactly 4 unique Scatters across one Free Spin and its cascades → +5 Free Spins, maximum 3 retriggers per Bonus round.
- Natural and Regular Bonus Buy: first winning connection activates only; second pays 2×; subsequent connections double to 512×; retrigger resets to 1×.
- Super Free Spins: starts at 2×; first winning connection pays 2×; subsequent connections double to 512×; multiplier carries across retriggers.
- Bonus Chaser: 4× purchase, no symbol, fresh 7×7 board, first connection activation-only, second pays 2×, doubles to 512×, persists until player disables or 10,000× Chaser payout cap. Settle pending cascade before disable. Natural Bonus interrupts Chaser.
- Overall max win: 50,000× base bet. RTP target: 96.5%, not certified.

## Implementation status on `feat/approved-rules-reconciliation`

| Area | Status |
|---|---|
| Authoritative approved rules document | Added |
| Python rules and eight-symbol inventory | Updated |
| Natural Bonus and exact retrigger state | Updated |
| Cascade cap removal and unique Scatter counting | Updated |
| Wild single-use cluster assignment | Updated |
| Per-connection bonus multiplier model | Updated |
| Paid-mode and Chaser diagnostic state models | Updated |
| Core Python tests | Rewritten; GitHub Actions runs queued, no passing result recorded |
| Stake Engine SDK adapter | Template-shaped files and mode declarations updated; gameplay parity incomplete |
| Chaser static-book representation | Technical blocker: player-controlled stop semantics unverified |
| Free Spin Scatter removal/tumble after retrigger | Not yet wired into cascade resolver; must be reconciled before parity sign-off |
| Discrete books / optimized LUTs | Not generated or certified |
| Web SDK event playback | Not integrated |
| RGS staging / Studio upload | Not performed |

## Math caveats

- Existing paytable values and symbol weights are provisional calibration inputs only.
- Python Monte Carlo is diagnostic; it does not prove final discrete-book RTP or rare-event probability.
- SDK compatibility requires pinned-source runtime checks and official format verification.
- Do not merge to main or claim production readiness until tests, SDK runtime, format checks, RGS staging and release gates pass.
