# VIOLENT NIGHT — Validation status

Last checked: 2026-12-10.
Working branch: feat/violent-night-clean-stake-package.
Latest pinned SDK runtime CI: Actions #187, commit 1f8696e6781b12a161138d882044115cb048c01b.
Latest Python math tests: Actions #160, commit e244b702cd408159fa70aba1830c438e8cddab9b (86 tests).
Latest complete expanded diagnostic workflow: Actions #133, commit e244b702cd408159fa70aba1830c438e8cddab9b (all three modes successful).

## Verified CI evidence

| Gate | Result | Evidence / scope |
|---|---|---|
| Python math unit tests | PASS | Actions #160: 86 tests, including Scatter persistence, payout-cap stop-before-refill, cap-suppressed retrigger, multiplier-adjusted cap settlement, reel spacing/count parity, RTP-percent/payout-quantile assertions and RGS 0.10x payout increments. |
| Pinned Stake Math SDK runtime compatibility | PASS | Actions #187: pinned dependencies, source compilation, actual Base/Bonus Buy/Super Free Spins rounds, optimization configuration validation, and required SDK entry-point/reel-asset checks. |
| SDK adapter and optimization-config tests | PASS | Actions #187: 39 tests, including max-win prevention of feature entry, zero-fence Free Spin reel routing, multi-batch force-key persistence, RGS payout increments, multiplier ordering, Wild allocation, Scatter/retrigger behavior, per-mode optimizer condition validation, fixed-board and 250 seeded-random-board Python/SDK cluster parity, full paytable parity and bonus multiplier progression parity. |
| Base diagnostic simulation | PASS — raw diagnostic only | Actions #133; artifact ID 16406593975; 10,000 rounds, seed 20261210. Raw observed RTP 2,308.732%; 95% CI 1,855.4179%–2,762.0461%; 68.58% at or below target return; 187 Natural Bonus triggers; 2,935 Free Spins; max round win 6,884.4×; zero cap hits. |
| Regular Bonus Buy diagnostic | PASS — raw diagnostic only | Actions #133; artifact ID 16406893840; 2,500 rounds, seed 20261211; 50× cost. Raw observed RTP 2,438.58568%; 95% CI 2,337.1806%–2,539.9908%; 9.76% at or below target return; 38,165 Free Spins; max round win 7,450.1×; zero cap hits. |
| Super Free Spins diagnostic | PASS — raw diagnostic only | Actions #133; artifact ID 16406738510; 2,500 rounds, seed 20261212; 100× cost. Raw observed RTP 2,951.3454%; 95% CI 2,851.6453%–3,051.0455%; 7.84% at or below target return; 38,665 Free Spins; max round win 13,054.6×; zero cap hits. |
| Per-mode optimization configuration | PASS — structural validation only | Actions #187 invokes the pinned SDK's verify_optimization_input; each mode's target RTP contributions sum to 96.5%. The Base remainder-fence average is checked against the minimum nonzero payout. Fixed-board Python/SDK cluster, Wild, full paytable and multiplier progression parity tests also pass. A separate non-publishing Rust optimizer workflow has been added; corrected diagnostic workflow #7 is running. No completed weighted-LUT evidence exists yet. |
| Weighted-book RTP / integer LUT verification | IN PROGRESS — non-publishing diagnostic | Workflow #7 is running; no completed weighted-LUT evidence exists yet. Generated files remain isolated to the runner/artifact. |
| RGS payout increments | PASS — provisional paytable only | Python and SDK now enforce the pinned verifier's 0.10× increments; paytable remains provisional and is not owner-certified math. |
| Client Vite/Svelte production build | PASS | Actions #8; corrected missing Svelte Vite plugin configuration and removed npm cache dependency on an absent lockfile. This validates compilation only, not game integration. |
| Full generated-book/event parity | PENDING | SDK smoke tests do not prove complete generated-book parity or Web SDK event playback. |

## Expanded payout-distribution diagnostics

These metrics describe sampled raw reel outcomes, not the final weighted LUT. Target return is mode cost × 0.965.

| Mode | Target return / round | P05 | P50 | P95 | Fraction at/below target | Fraction below cost |
|---|---:|---:|---:|---:|---:|---:|
| Base | 0.965× | 0× | 0.5× | 3.1× | 68.58% | 68.58% |
| Regular Bonus Buy | 48.25× | 21.995× | 774.1× | 3,719.06× | 9.76% | 10.00% |
| Super Free Spins | 96.5× | 57.35× | 2,376.4× | 7,923.335× | 7.84% | 7.88% |

Additional tail values:
- Base: minimum 0×; P01 0×; P10 0×; P90 2.2×; P99 730.646×.
- Regular Bonus Buy: P01 6.399×; P05 21.995×; P10 50.14×; P90 2,991.7×; P99 5,803.951×.
- Super Free Spins: P01 13.479×; P05 57.35×; P10 148.45×; P90 6,707.67×; P99 10,181.997×.

Additional return breakdown:
- Base total return: 230,873.2× over 10,000× wager; Base Game boards returned 7,552.7× and Free Spins returned 223,320.5×.
- Regular Bonus Buy total return: 3,048,232.1× over 125,000× wager; feature-entry boards returned 1,465.5× and Free Spins returned 3,046,766.6×.
- Super Free Spins total return: 7,378,363.5× over 250,000× wager; feature-entry boards returned 1,627.3× and Free Spins returned 7,376,736.2×.

## Diagnostic interpretation and safety

- Raw observed RTP relative to the 96.5% target: Base 23.92×; Regular Bonus Buy 25.27×; Super Free Spins 30.58×. These are unweighted raw Monte Carlo ratios, not final book RTP.
- Sampled outcomes exist below each mode's target return threshold. This makes weighted-book feasibility worth testing, but the fraction-at-or-below-target metric alone does not prove the pinned optimizer can achieve exact RTP with valid integer LUT weights, quotas and book constraints.
- The initial block-ordered reel pilot was pathological: it produced very long same-symbol runs, excessive cascades and repeated 50,000× cap hits. BR0/FR0 were replaced with deterministic randomized candidate strips preserving per-reel symbol counts, limiting circular same-symbol runs to three and spacing Scatter stops by at least seven positions.
- The expanded randomized-strip diagnostic produced zero 50,000× cap hits in all three sampled modes. The current strips/paytable remain provisional and are not approved production math.
- Do not scale the paytable merely to force raw Monte Carlo RTP to 96.5%. The pinned SDK's weighted outcome books and LUT determine final RTP.
- Preserve owner-approved multiplier mechanics. Do not change feature costs, retrigger rules or multiplier carry/reset behavior without explicit owner approval.
- Do not generate books/LUTs/index or claim 96.5% RTP until simulator-to-SDK parity and weighted-book feasibility are demonstrated.

## Current implementation and remaining release gates

- Owner-approved gameplay rules are recorded in stake-upload/spec/OWNER_APPROVED_RULESET.md and docs/OWNER_APPROVED_RULESET.md.
- Python Free Spin retrigger processing preserves Scatter positions on the final board; regression coverage passed. Python cascades now stop before refill when the remaining round cap is reached, and the SDK now prevents a new Free Game entry after the cap; cap lifecycle regression tests pass.
- Canonical SDK candidate: stake-upload/math-sdk/games/violent_night/.
- game_optimization.py now defines per-mode target conditions: Base wincap 0.001 + freegame 0.814 + basegame 0.150 + zero 0; Bonus Buy freegame 0.965; Super Free Spins freegame 0.965. The pinned SDK input validator accepts the configuration. Provisional paytable values were aligned to the SDK/RGS 0.10× payout increment.
- run.py retains the complete create-books → optimize → regenerate-configs → RGS-verification pipeline, but SDK_RULES_PARITY_VERIFIED remains False. A separate manual/non-publishing diagnostic workflow generates files only in its ephemeral runner and CI artifacts.
- Bonus Chaser remains player-controlled and excluded from SDK upload modes until the pinned SDK/RGS stop-control contract is proven.

| Remaining gate | Status |
|---|---|
| Complete diagnostic reports for approved SDK paid modes | Base, Regular Bonus Buy and Super Free Spins complete; artifacts uploaded |
| Simulator-to-SDK deterministic parity | Pending targeted audit of entry-board payout, connection ordering, multiplier progression, retrigger lifecycle and cumulative cap |
| Pinned SDK weighted-LUT optimizer execution | Non-publishing diagnostic workflow added; corrected run pending |
| Per-mode 96.5% weighted RTP and integer LUT verification | Pending actual optimizer run and independent checks |
| Generate and verify index.json, LUT CSV and book JSONL/JSONL.ZST | Blocked pending parity and optimizer success |
| Client visual demo build | PASS: Actions #8; client remains a local Math.random()/demo-credit prototype, not a live SDK/RGS client |
| Full Web SDK app fork/build and typed event playback | Not integrated; Super Free Spins/retrigger compatibility patch is implemented; pinned Cluster workspace build pending |
| Confirm provider/Studio bet-mode key | Pending |
| RGS staging, interrupted-round recovery and reconnect tests | Not tested |
| Bonus Chaser player-stop/RGS pricing contract | Unresolved; excluded from upload modes |
| Artwork, symbol mapping and final paytable presentation | Not integrated |
| Stake Studio upload/acceptance | Not done |

## Next actions

1. Complete deterministic Python-to-SDK parity checks for entry-board payouts, per-connection ordering, multiplier carry/reset, retriggers and cap accounting.
2. In a controlled non-publishing validation, run the pinned SDK optimizer using the validated target conditions; inspect integer LUT weights, quota compliance and per-mode RTP.
3. If the optimizer cannot reach target under valid constraints, calibrate only provisional paytable/reels/weights; preserve approved gameplay rules.
4. Generate and verify books/LUT/index only after parity and optimization pass.
5. Complete Web SDK event playback, provider bet-mode mapping, RGS staging/reconnect and Studio validation.

Do not merge to main or claim production readiness, RTP certification or Studio acceptance without reproducible evidence.
