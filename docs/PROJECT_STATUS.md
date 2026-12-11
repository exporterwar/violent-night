# VIOLENT NIGHT — Project Status

Last updated: 2026-12-11

The authoritative gameplay specification is OWNER_APPROVED_RULESET.md. It takes precedence over all older provisional notes. The 2026-12-11 SKULL amendment supersedes earlier WILD inventory statements.

## Approved product rules

- Minimum base bet: **$0.10 USD**, explicitly approved by the owner on 2026-12-11. The numeric paytable remains normalized to its $0.20 reference denomination; at a $0.10 wager, the same multipliers produce half the corresponding $0.20-reference dollar payouts. Final operator minBet/maxBet/stepBet must still be confirmed from the launched RGS configuration.

- 7×7 Cluster Pays; minimum cluster 5; orthogonal adjacency only.
- Exactly 8 symbol types: A, K, Q, J, MASK, RAVEN, SKULL, SCATTER. WILD has been removed; SKULL is a normal paying symbol with no substitution behavior. There is no Chaser symbol.
- SKULL is owner-approved as the highest-paying symbol, above RAVEN (2026-12-11). The exact 77-entry numeric paytable is owner-approved in `docs/OWNER_MATH_INPUTS.md` Section 2; reel-stop counts, starting weights, strip order and seed remain pending. Old WILD-era weights and reel strips are stale.
- Evaluate all winning clusters on a board, remove winning positions simultaneously, apply gravity/refill, and cascade until no wins remain. No arbitrary cascade cap.
- Natural Bonus: 4+ unique Scatters accumulated across one Base Game spin's initial board and cascades → exactly 10 Free Spins.
- Regular Bonus Buy: 50× base bet → 10 Free Spins.
- Super Free Spins Bonus Buy: 100× base bet → 10 Free Spins.
- Free Spins retrigger: 3 or more unique Scatters across one Free Spin and its cascades → +5 spins, maximum 3 retriggers.
- Scatter positions remain on the board through cascades and retrigger processing; the retrigger does not clear or tumble them.
- Natural/Regular Bonus: first winning connection pays 1×; second pays 2×; subsequent connections double to 512×; multiplier and connection progression carry through retriggers.
- Super Free Spins: starts at 2×; first connection pays 2×; subsequent connections double to 512×; multiplier carries across retriggers.
- Bonus Chaser: deferred to V2; excluded from V1 paid modes, math, frontend and publishing.
- Overall max win: 50,000× base bet. RTP target: 96.5%, not certified.

## Implementation and validation

- Symbol-inventory amendment (WILD removed; SKULL added as ordinary paying symbol): owner-approved 2026-12-11. Python rules/evaluator now enforce seven paying symbols plus Scatter and reject WILD. SKULL winning clusters fail closed because the approved paytable has not yet been wired into Python; reel migration remains pending.

| Area | Status |
|---|---|
| Authoritative owner-approved rules | Complete |
| Python diagnostic engine | Rules/evaluator enforce the eight-symbol V1 inventory, reject WILD and fail closed on every winning paying cluster because the approved V1 numeric paytable has not yet been wired into Python. Reel loading rejects legacy strips. Bonus Chaser and legacy Super Spin modes have been removed from V1 paid-mode and simulation code. |
| Python math tests | Actions run `48789103605` passed all 105 unit tests on commit `a0f889e266ca7f0e883dadc7b6e01765e35472f7`. Includes no-WILD inventory, SKULL fail-closed behavior, legacy-reel rejection and 9 independent exact-LUT audit tests. This is not full Python/SDK runtime parity. |
| Free Spin retrigger Scatter persistence defect | Fixed; regression tests pass |
| Max-win cap cascade lifecycle | Fixed in Python (stop before refill) and SDK (no Free Game entry after cap); regression tests pass |
| BR0/FR0 candidate strips | STALE: canonical strips still contain legacy WILD (`W`) and do not contain SKULL. Do not use for V1 math or publishing. |
| Canonical Stake Math SDK candidate | Scaffold exists at `stake-upload/math-sdk/games/violent_night/`; not currently runtime-compatible with the amended V1 symbol inventory. |
| Pinned SDK runtime | FAIL on runs #245 and #247; run #247 independently reproduced `ValueError: Symbol 'W' is not registered` on the real Base round. Config/compile/state checks pass; board generation fails. Actions #196 PASS was on older pre-amendment code. |
| SDK adapter and optimization-config tests | Actions #196 passed 42 tests on older Wild-era code; current amended V1 migration and runtime remain unverified. |
| Per-mode optimization configuration | Structurally validated in Actions #196; Base split 0.001 / 0.814 / 0 / 0.150 passes the minimum nonzero payout feasibility check |
| Raw diagnostic simulations | Actions #139 is a legacy WILD-era diagnostic only; not valid V1 evidence. Math Simulation Validation Actions #167 passed all three jobs after running the unit suite; its diagnostic simulation step was explicitly skipped in every mode because numeric V1 calibration inputs and Python/SDK parity are not approved. |
| Weighted-book RTP / integer LUT verification | Pending; non-publishing Rust optimizer diagnostic is queued; no completed weighted-LUT verification yet |
| Generated-book event parity | Pending |
| Bonus Chaser | Deferred to V2; excluded from all V1 implementation and publishing |
| Full Web SDK app and event playback | Pending |
| Provider/Studio bet-mode key and RGS staging | Pending |
| Studio upload/acceptance | Not done |

## Raw diagnostic results — not final RTP

The raw Monte Carlo RTP is unweighted and must not be confused with final LUT-weighted RTP. #139 reflects the Q15/Q23 rules and is diagnostic only. The exact owner-approved paytable is recorded in `docs/OWNER_MATH_INPUTS.md`; Python still has an empty default paytable and the SDK config still has a provisional table. No weighted LUT has been accepted.

| Mode | Raw observed RTP | 95% CI | Sample |
|---|---:|---:|---:|
| Base | 5,081.112% | 4,131.054%–6,031.170% | 10,000 |
| Regular Bonus Buy | 5,410.101% | 5,216.477%–5,603.724% | 2,500 |
| Super Free Spins | 2,982.004% | 2,883.418%–3,080.590% | 2,500 |

The outcome distributions contain sampled payouts at or below each mode's 96.5% target return threshold: Base 68.57%, Regular Bonus Buy 6.60%, Super Free Spins 7.92%. Raw sample mean/median ratios are Base 101.62, Regular Bonus Buy 1.30 and Super Free Spins 1.22. This does not prove that valid integer LUT weights can meet RTP, volatility and distribution quotas.

Those figures describe the legacy WILD-era candidate strips and must not be used to select or approve V1 symbol counts.

## V1 calibration tooling update

- Added `docs/MATH_CALIBRATION_PLAN.md` with separate reel-distribution and RGS LUT-weight calibration stages, the exact integer 96.5% RTP equation, and release gates.
- Added `math/src/violent_night/lut_audit.py`, an independent integer-arithmetic verifier for final LUT/book row IDs, payout equality, uint64 limits and exact per-mode RTP. Its 9 synthetic tests pass; no production books/LUTs exist yet.
- Replaced the old six-paying-symbol reel builder with a structural builder that requires explicit counts for all seven paying symbols plus Scatter. It does not supply defaults or approve any count vector.
- Disabled the old six-symbol pilot and search because they fixed WILD=3 and SCATTER=2.
- Marked the SDK's existing six-symbol payout tiers and SKULL tiers as unapproved; none may be used for calibration. Python `DEFAULT_RULES` still has an empty paytable and raises on any winning paying cluster; it must be wired to the already-approved exact table before diagnostic simulations.
- Updated the Math Simulation Validation workflow to skip legacy RTP diagnostics until V1 calibration inputs and Python/SDK parity are approved; Actions #167 passed all three jobs with simulation steps skipped.
- Actions run `48789103605` passed 105 unit tests. Actions run `48789103583` passed all three mode jobs; each ran the unit suite and explicitly skipped paid-mode diagnostics because approved numeric calibration inputs and Python/SDK parity are still missing. The new independent `violent_night.lut_audit` checker verifies row-by-row book/LUT IDs and payouts, uint64 bounds, and exact 96.5% RTP using integer arithmetic. Synthetic tests are not production LUT evidence.

## Optimization configuration

run.py now configures 10,000,000 paid rounds independently for Base, Regular Bonus Buy and Super Free Spins. The SDK_RULES_PARITY_VERIFIED gate remains False, so these 10M runs have not been started.

stake-upload/math-sdk/games/violent_night/game_optimization.py now declares:
- Base: 0.001 RTP contribution for wincap, 0.814 for freegame, 0.150 for basegame, 0 for zero. The basegame share now exceeds the minimum-payout feasibility bound.
- Regular Bonus Buy: 0.965 freegame target.
- Super Free Spins: 0.965 freegame target.

The pinned SDK's verify_optimization_input accepts these configurations in CI. Regression tests prove the Base remainder-fence average is not below the minimum nonzero cluster payout, and the older Python/SDK provisional paytables used the pinned RGS 0.10× payout increment; this is incompatible with 12 exact owner-approved entries. The SDK precision blocker remains unresolved. A non-publishing Rust optimizer workflow has been added; its corrected run is queued. No completed weighted-book RTP proof exists and no production books/LUTs have been committed or uploaded.

## Critical release gates

1. Complete deterministic Python-to-SDK parity for entry boards, payout ordering, multiplier progression, retrigger lifecycle and cumulative cap behavior.
2. Run the pinned SDK optimizer in a controlled non-publishing validation after parity is proven; verify integer LUT weights, target RTP and distribution quotas for every mode.
3. Generate books/LUT/index only after parity and optimization succeed; compare every LUT payout multiplier to its book row.
4. Build the complete pinned Web SDK app and replay all generated event sequences.
5. Keep Bonus Chaser excluded from V1; it is deferred to V2 by the owner-approved ruleset.
6. Confirm provider/Studio bet-mode key; test wallet settlement, interrupted-round recovery and reconnect in authorized staging.
7. Complete Studio validation and owner sign-off.

Do not merge to main or claim production readiness, RTP certification or Studio acceptance without reproducible evidence.
