# VIOLENT NIGHT — Validation status

Last checked: 2026-12-10.
Working branch: `feat/violent-night-clean-stake-package`.
Latest pinned SDK runtime CI: Actions #128, commit `c08c1c947861426413a81b884614c2ef8b1867d9`.
Latest verified Python math regression run: Actions #116, commit `cce3ee00949b10d75b0e724c365b8648f594edbe`.
Latest math unit workflow: Actions #142, passed on commit `8ad88ad68e2c71ce064447ffa43826193a8c0dc0` (82 tests).
Latest complete diagnostic workflow: Actions #115, attempt 2, completed successfully on commit `8ad88ad68e2c71ce064447ffa43826193a8c0dc0`.

## Verified CI evidence

| Gate | Result | Evidence / scope |
|---|---|---|
| Python math unit tests | PASS | Actions #116 passed 70 tests including Scatter-persistence regression. Latest Actions #142 passed the current complete suite: 82 tests. |
| Pinned Stake Math SDK runtime compatibility | PASS | Actions #128: dependency installation, compilation, real configuration/state instantiation, Base/Bonus Buy/Super Free Spins round smoke tests, adapter tests and required entry-point/reel-asset checks completed. |
| Adapter mechanics tests | PASS | Included in Actions #128; Natural/Regular first connection 1×, Super Free Spins first connection 2×, connection ordering, Wild assignment, Scatter/retrigger behavior and cap handling. |
| Base diagnostic simulation | PASS — diagnostic only | Actions #115 attempt 2; artifact `violent-night-base-diagnostic` (ID `16404128023`); 10,000 rounds, seed 20261210. Observed RTP 2,220.7695%; 95% CI 1,784.5192%–2,657.0198%; hit frequency 58.93%; 187 Natural Bonus triggers; 2,935 Free Spins; max round win 6,644.1×; zero 50,000× cap hits. |
| Regular Bonus Buy diagnostic | PASS — diagnostic only | Actions #115 attempt 2; artifact `violent-night-bonus_buy-diagnostic` (ID `16403398390`); 2,500 rounds, seed 20261211; 50× cost. Observed RTP 2,343.88388%; 95% CI 2,246.1493%–2,441.6185%; hit frequency 100%; 38,165 Free Spins; max round win 7,207.3×; zero cap hits. |
| Super Free Spins diagnostic | PASS — diagnostic only | Actions #115 attempt 2; artifact `violent-night-super_free_spins-diagnostic` (ID `16405116504`); 2,500 rounds, seed 20261212; 100× cost. Observed RTP 2,839.78114%; 95% CI 2,743.5223%–2,936.0399%; hit frequency 100%; 38,665 Free Spins; max round win 12,693.1×; zero cap hits. |
| Per-mode RTP calibration | BLOCKED | All three diagnostic modes are materially above the 96.5% target using provisional math. |
| Full generated-book/event parity | PENDING | Smoke tests do not prove final book/LUT parity or full Web SDK event playback. |

## Diagnostic interpretation and safety

- These are seeded Monte Carlo diagnostics against provisional reel strips/paytable, not certified RTP or exact final discrete-book results.
- Observed RTP relative to the 96.5% target: Base 23.01×; Regular Bonus Buy 24.29×; Super Free Spins 29.43×.
- Base: total return 222,076.95× against 10,000× wager. Base Game board returns were 7,287.40×; Free Spins returned 214,789.55×.
- Regular Bonus Buy: total return 2,929,854.85× against 125,000× wager. Feature-entry board returned 1,416.10×; Free Spins returned 2,928,438.75×.
- Super Free Spins: total return 7,099,452.85× against 250,000× wager. Feature-entry board returned 1,573.05×; Free Spins returned 7,097,879.80×.
- The completed reports show a severe over-target result. Preserve the owner-approved multiplier rules; do not silently change mechanics to conceal the result.
- Before tuning, audit Python/SDK parity and the full payout lifecycle: entry-board treatment, per-connection progression, cross-spin carry, retrigger reset/carry, and cumulative cap accounting. Then calibrate provisional paytable/reels/weights/distributions independently by paid mode.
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
| Complete diagnostic reports for approved SDK paid modes | Base, Regular Bonus Buy and Super Free Spins complete; artifacts uploaded |
| Review per-mode RTP/volatility/hit-frequency/feature-frequency outputs | Initial reports inspected; calibration analysis pending |
| Reconcile simulator-to-SDK lifecycle and payout parity | Pending targeted parity audit |
| Per-mode calibration to accepted RTP targets | Blocked by major over-target results |
| Generate and verify `index.json`, LUT CSV and book JSONL/JSONL.ZST | Blocked pending calibration and full parity |
| Full Web SDK app fork/build and typed event playback | Not integrated; guide/targeted retrigger patch only |
| Confirm provider/Studio RGS bet-mode key | Pending |
| RGS staging, interrupted-round recovery and reconnect tests | Not tested |
| Bonus Chaser player-stop/RGS pricing contract | Unresolved; excluded from upload modes |
| Artwork, symbol mapping and final paytable presentation | Not integrated |
| Stake Studio upload/acceptance | Not done |

## Next actions

1. Audit simulator-to-SDK parity for entry-board payouts, per-connection multiplier progression, cross-spin carry, retrigger reset/carry and cumulative cap accounting.
2. Diagnose why all provisional paid modes exceed the 96.5% target by 23×–29×, without changing owner-approved gameplay rules.
3. Calibrate provisional reel strips, paytable, symbol weights and SDK distribution quotas independently per paid mode.
4. Rerun seeded diagnostics with larger samples and inspect RTP, confidence intervals, volatility, hit/feature frequency and max-win behavior.
5. Only after parity and calibration pass, generate/verify books, LUTs and index.
6. Complete Web SDK playback, RGS staging/reconnect and Studio validation.

Do not merge to main or claim production readiness, RTP certification or Studio acceptance without reproducible evidence.
