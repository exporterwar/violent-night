# VIOLENT NIGHT — Validation status

Last checked: 2026-12-10.
Working branch: `feat/violent-night-clean-stake-package`.
Latest pinned SDK runtime CI: Actions #128, commit `c08c1c947861426413a81b884614c2ef8b1867d9`.
Latest verified Python math regression run: Actions #116, commit `cce3ee00949b10d75b0e724c365b8648f594edbe`.

## Verified CI evidence

| Gate | Result | Evidence / scope |
|---|---|---|
| Python math unit tests | PASS | Actions run #116 at commit `cce3ee0`; 70 tests passed, including regression coverage for Scatter persistence through retrigger processing and no retrigger-only tumble/refill. |
| Pinned Stake Math SDK runtime compatibility | PASS | Latest Actions run #128 at commit `c08c1c9`; dependency installation, compilation, real configuration/state instantiation, Base/Bonus Buy/Super Free Spins round smoke tests, adapter unit tests and required entry-point/reel-asset checks all completed successfully. |
| Earlier pinned SDK runtime compatibility | PASS | Actions run #120 at code baseline `5c888d1`; same runtime smoke-test scope passed before the latest documentation/comment reconciliation. |
| Adapter mechanics tests | PASS | Included in Actions run #128; tests cover Natural/Regular first connection at 1×, Super Free Spins first connection at 2×, connection ordering, Wild assignment, Scatter/retrigger behavior and cap handling. |
| Reproducible diagnostic simulations | NOT VERIFIED | Latest visible simulation attempt #86 was cancelled; no completed per-mode report artifacts are available. Do not treat simulation work as complete. |
| Prior SDK runtime attempt | FAIL — superseded | Run #119 exposed a Free Spin board-draw `KeyError: 'freegame'`; subsequent SDK runs #120 and #128 passed after the configuration/game-state correction. |
| Earlier math test attempt | FAIL — superseded | Run #113 had a multiplier expectation mismatch; later math test run #116 passed. |

## Current implementation and remaining release gates

- Owner-approved gameplay rules are recorded in `stake-upload/spec/OWNER_APPROVED_RULESET.md` and `docs/OWNER_APPROVED_RULESET.md`.
- Natural Bonus and Regular Bonus Buy: first winning connection pays 1×; next pays 2×; subsequent connections double to 512×.
- Super Free Spins: first winning connection pays 2×; progression carries across Free Spins/retriggers.
- Bonus Chaser is separate: first connection is activation-only, second pays 2×; it remains player-controlled and is excluded from the three-mode SDK upload configuration until the pinned SDK/RGS contract for player stop decisions is proven.
- Python Free Spin retrigger processing now preserves Scatter positions on the final board; regression coverage passed in Actions #116.
- Canonical SDK candidate: `stake-upload/math-sdk/games/violent_night/`.
- Reel strips, symbol weights and paytable remain provisional. 96.5% is a target, not measured or certified.
- `run.py` remains gated by `SDK_RULES_PARITY_VERIFIED = False`. Do not generate publishing books/LUTs/index from provisional math.

| Remaining gate | Status |
|---|---|
| Complete diagnostic simulation reports and artifact upload | Pending; latest attempt #86 cancelled |
| Review per-mode RTP/volatility/hit-frequency/feature-frequency outputs | Pending simulation artifacts |
| Per-mode calibration to accepted RTP targets | Not started |
| Generate and verify `index.json`, LUT CSV and book JSONL/JSONL.ZST | Blocked pending calibration and full parity |
| Full Web SDK app fork/build and typed event playback | Not integrated; guide/targeted retrigger patch only |
| Confirm provider/Studio RGS bet-mode key | Pending |
| RGS staging, interrupted-round recovery and reconnect tests | Not tested |
| Bonus Chaser player-stop/RGS pricing contract | Unresolved; excluded from upload modes |
| Artwork, symbol mapping and final paytable presentation | Not integrated |
| Stake Studio upload/acceptance | Not done |

## Next actions

1. Run and complete deterministic diagnostic simulations on the active feature branch; upload and inspect all mode reports.
2. Review simulation methodology and verify that every paid mode is represented with its approved cost and lifecycle.
3. Calibrate each paid mode independently and regenerate deterministic books/LUTs using the pinned SDK only after parity is established.
4. Build the complete Web SDK app from the pinned source, resolve the real provider bet-mode key, and replay generated books through every event handler.
5. Resolve the Chaser player-stop contract with the RGS/provider before adding Chaser to production upload.
6. Run RGS staging/reconnect and Studio validation; record exact revisions and artifacts.

Source review, unit tests and one-round SDK smoke tests do not substitute for full simulation, book verification, RGS staging or Studio acceptance. Do not mark a pending gate complete without reproducible evidence.
