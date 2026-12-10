# VIOLENT NIGHT — Validation status

Last checked: 2026-12-10.
Working branch: `feat/violent-night-clean-stake-package`.
Latest pinned SDK runtime CI: Actions #128, commit `c08c1c947861426413a81b884614c2ef8b1867d9`.
Latest verified Python math regression run: Actions #116, commit `cce3ee00949b10d75b0e724c365b8648f594edbe`.
Latest math unit workflow: Actions #142, passed on simulation-validation commit `8ad88ad68e2c71ce064447ffa43826193a8c0dc0`.

## Verified CI evidence

| Gate | Result | Evidence / scope |
|---|---|---|
| Python math unit tests | PASS | Actions run #116: 70 tests passed, including Scatter persistence regression. Latest Actions #142 also passed the complete current suite (82 tests). |
| Pinned Stake Math SDK runtime compatibility | PASS | Latest Actions run #128: dependency installation, compilation, real configuration/state instantiation, Base/Bonus Buy/Super Free Spins round smoke tests, adapter tests and required entry-point/reel-asset checks completed. |
| Adapter mechanics tests | PASS | Included in Actions #128; Natural/Regular first connection 1×, Super Free Spins first connection 2×, connection ordering, Wild assignment, Scatter/retrigger behavior and cap handling. |
| Base diagnostic simulation | PASS — diagnostic only | Math Simulation Validation #115, attempt 2, artifact `violent-night-base-diagnostic`, 10,000 rounds, seed 20261210. Observed RTP 2,220.7695%; 95% CI 1,784.5192%–2,657.0198%; hit frequency 58.93%; 187 bonus triggers; 2,935 Free Spins; max round win 6,644.1×; zero 50,000× cap hits. |
| Super Free Spins diagnostic | PASS — diagnostic only | Same workflow #115, attempt 2, artifact `violent-night-super_free_spins-diagnostic`, 2,500 rounds, seed 20261212. Observed RTP 2,839.78114%; 95% CI 2,743.5223%–2,936.0399%; hit frequency 100%; 38,665 Free Spins; max round win 12,693.1×; zero cap hits. |
| Regular Bonus Buy diagnostic | RUNNING / NOT YET VERIFIED | Workflow #115, attempt 2; job rerun is in progress after attempt 1 was cancelled. Do not treat as complete until artifact is uploaded and inspected. |
| Per-mode RTP calibration | BLOCKED | Both completed diagnostic modes are far above the 96.5% target using provisional math. This is a major calibration warning, not certified RTP. |
| Full generated-book/event parity | PENDING | Smoke tests do not prove final book/LUT parity or full Web SDK event playback. |
| Earlier simulation attempt | CANCELLED — superseded in part | Attempt 1 cancelled the two feature jobs; Base artifact was produced. Attempt 2 reran Base and Super Free Spins successfully; Bonus Buy is being rerun separately. |

## Interpretation and safety

- The current provisional paytable/reels are not remotely calibrated to the 96.5% target in the two completed diagnostic reports.
- Base observed RTP is approximately 23.01 times the 96.5% target. Super Free Spins observed RTP is approximately 29.43 times the target.
- In Base, the diagnostic returned 214,789.55× through Free Spins over 10,000 base rounds, compared with 7,287.40× from Base Game boards.
- Super Free Spins returned 7,097,879.80× over 2,500 purchases at 100× cost. The feature multiplier carry-forward rule is approved and must not be changed merely to hide this result.
- These are seeded Monte Carlo diagnostics against provisional reel strips/paytable and the current simulator. They are not exact discrete-book RTP, certification, or evidence that the approved design itself must change.
- Before tuning, inspect the Bonus Buy report and audit the simulator against the approved per-connection lifecycle and the SDK implementation. Preserve the approved multiplier rules; calibrate provisional paytable/reels/weights/distributions independently by paid mode.
- Do not generate books/LUTs/index or claim 96.5% RTP until the discrepancy is understood and the parity/calibration gate is explicitly reviewed.

## Current implementation and remaining release gates

- Owner-approved gameplay rules are recorded in `stake-upload/spec/OWNER_APPROVED_RULESET.md` and `docs/OWNER_APPROVED_RULESET.md`.
- Natural Bonus and Regular Bonus Buy: first winning connection pays 1×; next pays 2×; subsequent connections double to 512×; retrigger resets to 1×.
- Super Free Spins: first winning connection pays 2×; progression carries across Free Spins/retriggers.
- Bonus Chaser remains player-controlled and excluded from SDK upload modes until the pinned SDK/RGS stop-control contract is proven.
- Python Free Spin retrigger processing preserves Scatter positions on the final board; regression coverage passed.
- Canonical SDK candidate: `stake-upload/math-sdk/games/violent_night/`.
- `run.py` remains gated by `SDK_RULES_PARITY_VERIFIED = False`.

| Remaining gate | Status |
|---|---|
| Complete diagnostic reports for all approved SDK paid modes | Base and Super Free Spins complete; Bonus Buy rerun in progress |
| Review per-mode RTP/volatility/hit-frequency/feature-frequency outputs | Partial; Base and Super Free Spins inspected, Bonus Buy pending |
| Reconcile simulator-to-SDK lifecycle and payout parity | Pending |
| Per-mode calibration to accepted RTP targets | Blocked by major over-target results |
| Generate and verify `index.json`, LUT CSV and book JSONL/JSONL.ZST | Blocked pending calibration and full parity |
| Full Web SDK app fork/build and typed event playback | Not integrated; guide/targeted retrigger patch only |
| Confirm provider/Studio RGS bet-mode key | Pending |
| RGS staging, interrupted-round recovery and reconnect tests | Not tested |
| Bonus Chaser player-stop/RGS pricing contract | Unresolved; excluded from upload modes |
| Artwork, symbol mapping and final paytable presentation | Not integrated |
| Stake Studio upload/acceptance | Not done |

## Next actions

1. Finish and inspect the Bonus Buy artifact.
2. Audit Python/SDK payout parity and confirm the simulation's paid-mode entry-board treatment, connection ordering, multiplier carry, retrigger and cap accounting.
3. Diagnose the very high feature returns without changing owner-approved mechanics.
4. Calibrate provisional reel strips, paytable and weights independently per paid mode; rerun deterministic diagnostics with larger samples.
5. Only after parity and calibration pass, generate/verify books, LUTs and index.
6. Complete Web SDK playback, RGS staging/reconnect and Studio validation.

Do not merge to main or claim production readiness, RTP certification or Studio acceptance without reproducible evidence.
