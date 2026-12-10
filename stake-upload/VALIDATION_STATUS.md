# VIOLENT NIGHT — Validation status

Last checked: 2026-12-10.
Working branch: `feat/violent-night-clean-stake-package`.
Current branch head at review: `5c888d1a90f7a519bb7cb2c7081706941f0c3e27`.

## Verified CI evidence

| Gate | Result | Evidence / scope |
|---|---|---|
| Pinned Stake Math SDK runtime compatibility | PASS | Actions run #120, commit `5c888d1`; all job steps completed, including real Base, Bonus Buy and Super Free Spins round smoke tests, adapter unit tests, and required entry-point/reel-asset checks. |
| Math engine unit tests | PASS | Actions run #114, commit `f74a3a7`; install and full unittest discovery passed. Math source did not change between this commit and current branch head. |
| Reproducible diagnostic simulations | IN PROGRESS | Actions run #84, commit `f74a3a7`; unit tests passed; five-mode diagnostic simulation step still running. No report artifacts are available yet. |
| Prior SDK runtime attempt | FAIL — superseded | Run #119 exposed `KeyError: 'freegame'` in a real Free Spin board draw. The subsequent current-head SDK run #120 passed after the game-state/entry configuration correction. |
| Earlier math test attempt | FAIL — superseded | Run #113 had a multiplier expectation mismatch. Run #114 passed after the test and payout-order expectation were corrected. |

## Current implementation and remaining release gates

- Approved V1 gameplay rules are recorded in `stake-upload/spec/OWNER_APPROVED_RULESET.md`.
- Natural Bonus and Regular Bonus Buy: first winning connection pays 1x; next pays 2x; subsequent connections double to 512x.
- Super Free Spins: first winning connection pays 2x and progression carries across Free Spins/retriggers.
- Bonus Chaser remains a separately purchased feature with its own activation-only first connection and player-controlled stop behavior. It is intentionally excluded from the three-mode Math SDK upload configuration until the pinned SDK/RGS contract for player stop decisions is proven.
- The canonical SDK candidate is `stake-upload/math-sdk/games/violent_night/`. Runtime smoke tests now pass against the pinned SDK revision.
- Reel strips, symbol weights and paytable remain provisional. The 96.5% figure is a target, not a measured or certified RTP.
- `run.py` remains gated. Do not generate publishing books/LUTs/index from provisional math.

| Remaining gate | Status |
|---|---|
| Complete diagnostic simulation reports and artifact upload | Running; await run #84 |
| Review per-mode RTP/volatility/hit-frequency/feature-frequency outputs | Pending simulation artifacts |
| Per-mode calibration to accepted RTP targets | Not started |
| Generate and verify `index.json`, LUT CSV and book JSONL/JSONL.ZST | Blocked pending calibration and math parity |
| Full Web SDK app fork/build and typed event playback | Not integrated; guide/targeted retrigger patch only |
| Confirm provider/Studio RGS bet-mode key | Pending |
| RGS staging, interrupted-round recovery and reconnect tests | Not tested |
| Bonus Chaser player-stop/RGS pricing contract | Unresolved; excluded from upload modes |
| Artwork, symbol mapping and final paytable presentation | Not integrated |
| Stake Studio upload/acceptance | Not done |

## Next actions

1. Wait for diagnostic simulation run #84 and inspect all mode reports; do not infer RTP from unit tests or SDK smoke tests.
2. Review simulation methodology and confirm all paid modes are represented correctly before treating the outputs as calibration evidence.
3. Calibrate each paid mode independently and regenerate deterministic books/LUTs using the pinned SDK.
4. Build the complete Web SDK app from the pinned source, resolve the real provider bet-mode key, and replay generated books through every event handler.
5. Resolve the Chaser player-stop contract with the RGS/provider before adding Chaser to the production upload.
6. Run RGS staging/reconnect and Studio validation; record exact revisions and artifacts.

Source review, unit tests, and a one-round SDK smoke test are not substitutes for full simulation, book verification, RGS staging, or Studio acceptance. Do not mark any pending gate complete without reproducible evidence.
