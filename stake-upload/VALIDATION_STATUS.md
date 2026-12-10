# VIOLENT NIGHT — Validation Status

Last checked: 2026-12-10
Working branch: feat/violent-night-clean-stake-package
Canonical SDK candidate: stake-upload/math-sdk/games/violent_night/
Pinned Math SDK: 141b4e89065ac4400769709a919259a923430c4d
Pinned Web SDK: 1843d60cedb94b390e641b563f32ad64353bec5e

## Latest verified CI evidence

| Gate | Result | Evidence / scope |
|---|---|---|
| Python Math Engine Tests | PASS | Actions #164, commit ff70a52679dace3c67d08a68a680bce8c5e2f12f; 88 tests. Includes 3+ Scatter retrigger, multiplier preservation, cap clipping and existing math regression coverage. |
| Math Simulation Validation | PASS — diagnostic only | Actions #136, commit ff70a52679dace3c67d08a68a680bce8c5e2f12f; Base, Bonus Buy and Super Free Spins jobs all passed. Base 10,000 rounds; Bonus Buy 2,500; Super Free Spins 2,500. |
| Pinned Stake Engine SDK Runtime | PASS | Actions #194, commit 9ffbdf8c90f53bc88901b0846e1912c58997fa18; pinned dependencies installed, game source compiled, actual Base/Bonus Buy/Super Free Spins configuration/state instantiated, required SDK entry points and reel assets verified. |
| SDK adapter / optimization / parity tests | PASS | Actions #194; 41 tests. Includes 3+ Scatter retriggers, Natural/Regular/Super multiplier preservation, fixed-board and seeded-board cluster checks, Wild allocation, paytable, routing, payout increments and adapter mechanics. |
| Client visual demo build | PASS — not RGS integration | Actions #8; compilation only. Client remains a local demo, not a production Web SDK/RGS frontend. |
| Weighted-LUT RTP / integer LUT verification | PENDING | No accepted weighted LUT exists. Raw Monte Carlo diagnostics do not certify theoretical RTP. |
| Full generated-book/event parity | PENDING | Fixed/seeded board and runtime tests are partial; full lifecycle and event metadata parity are not proven. |
| RGS staging / wallet settlement / reconnect | PENDING | No authorized provider staging validation yet. |
| Studio upload/acceptance | NOT DONE | No final package has been uploaded. |

The earlier intermediate CI failures on commit f45d242 were resolved: the Python cascade syntax was corrected in ff70a526, stale SDK expectations were updated in 9ffbdf8, and the later Math, Simulation and SDK Runtime workflows passed.

## RTP accounting — official Math SDK model

The final theoretical RTP is calculated exactly from the integer weights in each mode's final LUT:

    RTP(mode) = (sum(weight_i * payout_i_in_base_bet_units) / sum(weight_i)) / mode_cost

The RGS debit is base bet × mode cost. Payout multipliers are in base-bet units; do not multiply them by the mode cost again. At 96.5% target:
- Base, cost 1×: weighted mean payout 0.965× base bet.
- Regular Bonus Buy, cost 50×: weighted mean payout 48.25× base bet.
- Super Free Spins, cost 100×: weighted mean payout 96.5× base bet.

Stake Engine's published per-mode RTP acceptance band is 96.0%–96.7%. The owner-selected 96.5% ±0.1 percentage-point target is a stricter project gate. Monte Carlo diagnostics are useful for book generation and distribution analysis, but final RTP must be read from the weighted LUT and checked by the pinned SDK/RGS verifier.

The pinned SDK verifier also applies Studio risk checks beyond RTP, including Base standard-deviation minimum 0.6, maximum mode cost/payout limits, volatility, worst-tail CVaR, tail liability and big-win frequency. The Q39–Q41 volatility profiles must satisfy those checks.

## Diagnostic artifacts after Q15/Q23 update

Math Simulation Validation #136 produced:
- Base artifact ID 16416421063, SHA-256 0047af716ca7903d23ff127d5bb3140b58278a61724bf1d400fb572918cf002d.
- Regular Bonus Buy artifact ID 16415736866, SHA-256 3a2eb97a25685e134f801686be560191449e060840e7d0ccd7392b8b83f9af68.
- Super Free Spins artifact ID 16415048139, SHA-256 439881364e2f89330783137e96d3f2ccfbf0af2ab9936adb05fe5053432dc4eb.

These are post-Q15/Q23 diagnostic artifacts. Their raw metrics have not yet been reviewed and must not be quoted as final RTP. Older Actions #133 raw payout metrics predate the multiplier-preserving and 3+ Scatter changes and are historical only.

## Current owner-approved mechanics now implemented

- Q15: Natural/Regular retriggers preserve multiplier and connection progression; no reset.
- Q17: Super Free Spins retriggers preserve multiplier and connection progression.
- Q23: 3+ unique Scatters across the completed Free Spin cascade chain award +5 Free Spins.
- Q12/Q24: Maximum three retriggers; no fourth award.
- Q13: Overall cap remains 50,000× base bet.

## Remaining release gates

1. Define and test the canonical Q28 grid index / lexicographical position ordering across Python and SDK.
2. Prove full deterministic Python↔SDK round lifecycle parity, including event metadata, multi-cascade Free Spins, retriggers and cap clipping.
3. Reconcile the provisional symbol distribution: BR0/FR0 currently have RAVEN=22 stops per reel; owner ruleset says RAVEN=20. Do not calibrate until the starting distribution is approved.
4. Separate reel-symbol probability calibration from the native SDK optimizer, which reweights complete outcome rows in the LUT.
5. Define numerical per-mode volatility targets for Base Low, Regular Bonus Buy Medium and Super Free Spins Very High, while passing all SDK/Studio risk checks.
6. Change run.py from Base 10M / Bonus Buy 1M / Super FS 1M to the owner-approved 10M paid rounds for every mode after parity is proven.
7. Run the pinned SDK optimizer in non-publishing validation and verify exact weighted RTP, integer LUT weights, distribution quotas, uint64 weight totals and payout/book hashes.
8. Build the full pinned Web SDK app, implement RGS wallet flow, /bet/event playback checkpoints, reconnect, bet preference, active-round locking, Max Win celebration and final summary.
9. Confirm provider/Studio bet-mode keys and verify mode costs, >2× bet confirmation, wallet settlement and interrupted-round recovery in authorized staging.
10. Only after all gates pass, generate final books/LUT/index, record immutable hashes/version metadata and request Studio review.

No final weighted RTP certification, RGS readiness or Studio approval is claimed.
