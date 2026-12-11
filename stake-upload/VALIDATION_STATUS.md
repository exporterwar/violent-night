# VIOLENT NIGHT — Validation Status

Last checked: 2026-12-11
Working branch: feat/violent-night-clean-stake-package
Canonical SDK candidate: stake-upload/math-sdk/games/violent_night/
Pinned Math SDK: 141b4e89065ac4400769709a919259a923430c4d
Pinned Web SDK: 1843d60cedb94b390e641b563f32ad64353bec5e

## Current blocking CI audit — 2026-12-11

The latest inspected Stake Engine SDK runtime workflows #245 and #247 are **FAIL**. Run #247 (commit `9be875dd62faab35260e30a468561433d273ac32`) independently reproduced the same failure. Configuration, compilation, SDK state construction and repeat-lifecycle checks passed; the real Base Game round then failed during board generation. Configuration and compilation succeeded, but the real Base Game round failed during board generation with `ValueError: Symbol 'W' is not registered`. The canonical BR0/FR0 reel strips still contain the legacy `W` code while the amended V1 configuration no longer registers WILD. This is a source-level migration mismatch; do not fix it by registering WILD again or mechanically renaming WILD stops to SKULL. The approved SKULL payout tiers and starting weight are unspecified, so reel/paytable migration remains blocked pending a mathematically valid calibration design.

The owner-approved numeric paytable is recorded in `docs/OWNER_MATH_INPUTS.md` Section 2. Python `DEFAULT_RULES` is still empty and the SDK `game_config.py` still contains a provisional legacy table; neither implementation yet uses the approved table. The canonical SDK BR0/FR0 strips still contain W and omit SKULL. No paytable, reel strips, books or LUTs were changed in this alignment pass.

## Latest verified CI

| Gate | Result | Evidence |
|---|---|---|
| Python Math Engine Tests | PASS — 102 unit tests | Actions run `48790336353`, commit `23c244fa8714115d5eccdc44c36aa9584c9139ba`; covers the eight-symbol V1 inventory, no-WILD cluster evaluation, fail-closed unapproved paytable, V2/legacy mode removal, legacy-reel rejection and synthetic exact-LUT audit tests. This is not full Python/SDK runtime parity. |
| Math Simulation Validation | GATED — no current V1 simulation evidence | Legacy Actions #139 used WILD-era rules/strips and is not valid V1 evidence. Workflow #167 completed successfully across all three mode jobs; each job passed the unit suite and explicitly skipped Monte Carlo diagnostics because numeric V1 calibration inputs and Python/SDK parity are not approved. |
| Pinned Stake Engine SDK Runtime | FAIL — latest inspected run | Actions #247 on commit `9be875dd62faab35260e30a468561433d273ac32` reproduced the real Base Game round failure: `ValueError: Symbol 'W' is not registered`. Configuration/compile/state/repeat checks passed; the actual Base round failed. Actions #245 also failed for the same missing symbol. Earlier Actions #196 PASS applies to older pre-amendment code only. |
| SDK adapter / optimization / parity tests | PASS | Actions #196; 42 tests, including 3+ Scatter, all-mode multiplier preservation and 10M configuration. |
| Client visual demo build | PASS — not RGS integration | Actions #8; compilation only. |
| Weighted-LUT RTP / integer LUT verification | PENDING | No accepted weighted LUT exists. |
| Full generated-book/event parity | PENDING | Fixed/seeded board tests are partial; full lifecycle and event metadata parity are not proven. |
| RGS staging / wallet / reconnect | PENDING | Not validated in provider staging. |
| Studio upload/acceptance | NOT DONE | No final package uploaded. |

## V1 calibration tooling update — 2026-12-11

- Added `docs/MATH_CALIBRATION_PLAN.md`; it separates reel-strip symbol probabilities from Stake RGS lookup-table outcome weights and defines the exact integer 96.5% RTP condition for each paid mode.
- Added `math/src/violent_night/lut_audit.py`, an independent exact-integer audit for final LUT and JSONL/Zstandard book row alignment, uint64 bounds and per-mode 96.5% RTP. Compressed-book support is an optional `audit` dependency (`zstandard==0.23.0`).
- Owner-approved paytable exists in `docs/OWNER_MATH_INPUTS.md` Section 2; Python `DEFAULT_RULES` remains empty and fails closed pending implementation. Do not describe the numeric tiers as unapproved. Bonus Chaser and legacy Super Spin modes are removed from V1 paid-mode and simulation code.
- The structural candidate-strip builder now requires an explicit complete vector for A, K, Q, J, MASK, RAVEN, SKULL and S. It supplies no production counts or assumed strip length.
- The old six-paying-symbol pilot and search are disabled because they hard-coded WILD=3 and SCATTER=2.
- The SDK's entire numeric paytable, including SKULL placeholder values, is provisional and must not be used for math generation. It does not match the exact owner-approved 77-entry table.
- Math Engine Tests run `48790336353` passed 102 unit tests. The independent exact-LUT audit tests verify integer RTP arithmetic and row-by-row book/LUT payout alignment on synthetic fixtures. Math Simulation Validation run `48790336417` passed all three jobs; each ran the unit suite and explicitly skipped paid-mode diagnostics. No Monte Carlo or weighted-LUT RTP is claimed.
- The Math Simulation Validation workflow is gated off for future runs. No current V1 Monte Carlo or weighted-LUT RTP is claimed.

## Exact RTP calculation

The final theoretical RTP is calculated from integer LUT weights:

    RTP(mode) = (sum(weight_i * payout_i_in_base_bet_units) / sum(weight_i)) / mode_cost

The RGS debit is base bet × mode cost. Payout multipliers are in base-bet units. At 96.5%:
- Base cost 1×: expected weighted payout 0.965× base bet.
- Regular Bonus Buy cost 50×: expected weighted payout 48.25× base bet.
- Super Free Spins cost 100×: expected weighted payout 96.5× base bet.

Stake's published per-mode RTP band is 96.0%–96.7%; the owner target 96.5% ±0.1 percentage point is stricter. Monte Carlo is diagnostic, not final weighted RTP.

## Pinned SDK verifier limits

The pinned SDK verifier (utils/rgs_verification.py) enforces:
- RTP 0.960–0.967, rounded to four decimals.
- At least one 1× base mode; max mode cost 50,000×; max payout 1,000,000×.
- Base standard deviation minimum 0.6.
- Risk limits: top win ≤100,000×; cost multiplier ≤5,000×; standard deviation ≤60 after cost normalization.
- Worst 0.1% CVaR ≤700 after cost normalization and ≤50,000× absolute.
- Tail liability: ETL40 ≤0.9; ETL10000 ≤0.8; combined ≤1.5; absolute combined ≤10,000×.
- Big-win frequency: ≥5,000× ≤5%; ≥10,000× ≤1%; ≥25,000× ≤0.5%; ≥50,000× ≤0.1%; ≥100,000× ≤0.05%.

## Raw diagnostic results — not final RTP

Math Simulation Validation #139 used BR0+FR0:
| Mode | Cost | Sample | Raw RTP | Average payout per round | Median payout | Raw mean/median | Raw std / mode cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| Base | 1× | 10,000 | 5,081.112% | 50.81112× base bet | 0.5× | 101.62 | 484.72 |
| Regular Bonus Buy | 50× | 2,500 | 5,410.101% | 2,705.05028× base bet | 2,088× | 1.30 | 49.39 |
| Super Free Spins | 100× | 2,500 | 2,982.004% | 2,982.00428× base bet | 2,440.95× | 1.22 | 25.15 |

At-or-below-target sample fractions: Base 68.57%, Regular Bonus Buy 6.60%, Super Free Spins 7.92%. Average cascades per round: 1.0777, 13.1568, 13.1412. No sample hit the 50,000× cap. Raw Base standard deviation normalized by mode cost is 484.72, above the verifier's 60 maximum; Bonus Buy and Super FS raw values are 49.39 and 25.15. These are unweighted sample statistics, not final weighted-LUT RTP or final volatility; the final weighted LUT must pass every risk check.

Artifacts:
- Base ID 16415288425, SHA-256 18778a315cb76550c784b4c942490ea5f4e7b01cd6beb5d58569c339c16725b3.
- Regular Bonus Buy ID 16415758160, SHA-256 beafda76f9dbf2e2cf71372088ca75255de73878278089ad20f1dae391c83d08.
- Super Free Spins ID 16416542937, SHA-256 fe33c3e95b49aaa964acef607a7a1bc837f4682baa6537cd0ca36fc53d290c1b.

## Symbol inventory amendment — migration required

Owner approved removing WILD and adding SKULL as an ordinary paying symbol on 2026-12-11; SKULL must be the highest-paying symbol, above RAVEN. Exact numeric payout tiers are approved in `docs/OWNER_MATH_INPUTS.md`; starting reel weights/counts and strip order remain pending. Python rules/evaluator now reflect the amended eight-symbol inventory and no-WILD cluster behavior. The default Python paytable is still empty and every winning paying cluster fails closed because the approved table has not yet been wired into Python. The canonical Stake SDK strips still contain legacy WILD and omit SKULL; its six-symbol payout tiers and SKULL placeholder are unapproved. Bonus Chaser and legacy Super Spin modes have been removed from V1 math/paid-mode simulation. The Python simulator rejects legacy strips. No V1 simulation, LUT generation or publishing validation has been performed. The book-generation gate remains closed.

## Implemented owner decisions

- Q5: run.py configures 10M paid rounds independently for all three modes; SDK_RULES_PARITY_VERIFIED remains False, so these runs have not started.
- Q15/Q17: Natural, Regular and Super multipliers/connection progression persist through retriggers.
- Q23: 3+ unique Scatters award +5 FS.
- Q12/Q24: maximum three retriggers; no fourth award.
- Q13: overall cap 50,000× base bet.

## Remaining gates

1. Define canonical Q28 grid-index / position-list ordering across Python and SDK.
2. Prove full Python↔SDK lifecycle and event metadata parity.
3. Rebuild BR0/FR0 strips from the amended eight-symbol inventory (seven paying symbols plus Scatter); current strips still contain legacy WILD and do not contain SKULL.
4. Separate symbol-weight calibration from native SDK outcome-LUT optimization.
5. Define numerical per-mode volatility constraints and pass all risk checks.
6. Run the configured 10M per-mode simulations only after full parity.
7. Verify exact weighted RTP, integer LUT weights, distribution quotas, uint64 totals and book/LUT payout hashes.
8. Build full Web SDK/RGS frontend and validate wallet, /bet/event recovery, reconnect, bet persistence and Max Win flow.
9. Confirm provider/Studio mode keys, >2× bet confirmation and staging settlement.
10. Generate/publish final package only after every gate passes.

No final RTP certification, RGS readiness or Studio approval is claimed.
