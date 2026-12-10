# VIOLENT NIGHT — Stake Engine Q1–Q63 Cross-Check

Date: 2026-12-10
Repository: exporterwar/violent-night
Working branch: feat/violent-night-clean-stake-package
Canonical SDK candidate: stake-upload/math-sdk/games/violent_night/
Pinned Math SDK: 141b4e89065ac4400769709a919259a923430c4d
Pinned Web SDK: 1843d60cedb94b390e641b563f32ad64353bec5e

This audit has now driven the first gated integration step. Q15/Q23 code and tests are updated on the active branch; final book/LUT generation remains blocked until full parity and weighted-LUT verification pass.

## 1. Official architecture and RTP

Stake Engine uses precomputed finite outcomes. The Math SDK generates complete round-event books and a per-mode lookup table (LUT). The RGS selects an outcome using the LUT weight and returns the stored events. The frontend replays those events; it does not generate outcomes or calculate authoritative payouts.

For outcome i:
- w_i = integer LUT selection weight.
- p_i = payout multiplier in base-bet units.
- W = sum of all w_i.
- C = the mode cost multiplier.

Exact theoretical mode RTP:

    RTP(mode) = (sum(w_i * p_i) / sum(w_i)) / C

Payouts in the LUT/book are not multiplied by mode cost. The RGS debit is base bet × mode cost. At a 96.5% target:
- Base, cost 1×: weighted mean payout = 0.965× base bet.
- Regular Bonus Buy, cost 50×: weighted mean payout = 48.25× base bet.
- Super Free Spins, cost 100×: weighted mean payout = 96.5× base bet.

Example: if base bet is ₹10, a 50× Bonus Buy debits ₹500. A 96.5% theoretical RTP means expected payout ₹482.50, not ₹482.50 multiplied by 50 again.

Stake Engine's published per-mode RTP band is 96.0%–96.7%. The owner-selected 96.5% ±0.1 percentage-point band is a stricter project target inside that range. Exact theoretical RTP comes from the final weighted LUT, not the raw unweighted Monte Carlo average. Monte Carlo generates and diagnoses the outcome book; it is not a substitute for exact weighted-LUT calculation.

Official references:
- https://stake-engine.com/docs
- https://stake-engine.com/docs/math
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/optimization-algorithm
- https://stake-engine.com/docs/math/utilities
- https://stake-engine.com/docs/rgs
- https://stake-engine.com/docs/rgs/wallet
- https://stake-engine.com/docs/approval-guidelines
- https://stake-engine.com/docs/approval-guidelines/front-end-communication
- https://stake-engine.com/docs/approval-guidelines/submission-checklist
- https://stake-engine.com/docs/faq
- https://stake-engine.com/docs-content/distribution_optimization.pdf

## 2. Q1–Q63 decision audit

| Q | Decision | Cross-check |
|---|---|---|
| 1 | Each paid mode independently targets 96.5%. | Supported. Stake requires each mode to be within 96.0%–96.7%; separate mode LUTs/costs are supported. |
| 2 | Bonus Buy price is the full wager; costs 50× and 100×. | Supported. RGS debit = base bet × mode cost. RTP denominator is mode cost; do not multiply payout by cost again. |
| 3 | Count full lifecycle payout, including cascades, FS and retriggers once. | Supported by complete precomputed round payout; verify each book total includes every component exactly once. |
| 4 | RTP tolerance ±0.1 percentage point. | Project-specific stricter gate, not Stake's published tolerance. Check exact weighted LUT. |
| 5 | 10M paid rounds per mode. | run.py now configures 10M for Base, Regular Bonus Buy and Super Free Spins. This is the owner-selected simulation target, not a Stake minimum. The 10M runs remain blocked until full parity is proven. |
| 6 | Exact Q6 wording/answer was not recovered from the available project record. | Do not infer it; recover original answer before final sign-off if it affects implementation. |
| 7 | Separate Base, Bonus Buy and Super FS simulations. | Supported by separate modes, books and LUTs. |
| 8 | Seeded Python RNG for reproducible math validation and SDK simulation; do not assume same seed means same outputs. | Supported. Pinned Math SDK uses Python random.seed(sim + 1) for offline simulation. Production RGS weighted selection is separate. |
| 9 | Bonus Buy simulation is a separate purchase and includes its complete bonus lifecycle. | Supported by forced feature-entry mode distributions; verify full FS lifecycle in each book. |
| 10 | Base RTP includes Natural FS; report FS contribution separately without double-counting. | Supported. Base book final payout includes base-game and free-game wins; split analytics are not extra wagers. |
| 11 | Initial Natural FS and retrigger FS share one accounting bucket. | Supported as an analytics choice; no additional wager is created by a retrigger. |
| 12 | Maximum 3 retriggers, +5 FS each. | Current code enforces max 3. |
| 13 | 50,000× base-bet cap, exact clipping and stop. | Supported as game logic; verify every book payout and ensure no later cascade/FS events occur after cap. |
| 14 | Settle each connection in ascending base payout order; remove all winning positions simultaneously. | Fixed-fixture Python/SDK tests now verify connection order, simultaneous cap allocation and the real SDK tumble board. Full generated-book parity remains pending. |
| 15 | Natural/Regular retriggers preserve current multiplier. | Implemented in Python math and SDK adapter. Python/SDK retrigger state and freeSpinRetrigger event parity pass in SDK Runtime #213; full generated-book and Web SDK playback parity remain pending. |
| 16 | Multiplier caps at 512×. | Implemented in Python/SDK adapter; retain tests. |
| 17 | Super FS starts at 2× and carries multiplier through retriggers. | Implemented in SDK adapter; event/frontend parity remains required. |
| 18 | Wild substitutes six paying symbols, never Scatter. | Implemented in Python/SDK adapter; fixed-board and seeded-board parity tests exist. |
| 19 | Wild pays substituted symbol's ordinary paytable; no Wild-only payout. | Current evaluation design supports this; keep explicit edge tests. |
| 20 | Scatter identity persists across full cascade chain. | Python Scatter counts now match a fixed fixture executed through the pinned SDK's real tumble_board implementation, including a surviving Scatter and a newly refilled Scatter. Long generated-book lifecycle parity remains pending. |
| 21 | 4+ unique Scatters over Base spin/cascades trigger 10 FS. | Implemented in SDK adapter; trigger thresholds and event handlers are covered by SDK tests. Full generated-book event sequence remains pending. |
| 22 | Retrigger Scatters count across full FS cascade chain. | Implemented as per-Free-Spin cascade-wide unique-Scatter tracking; fixed real-SDK tumble identity parity passes. Full generated-book parity remains pending. |
| 23 | 3+ unique Scatters, including 5–7, trigger +5 FS; max 3 retriggers. | Implemented in Python config/state/cascade, SDK adapter and force-trigger map; tests cover threshold, below-threshold, 5–7 Scatters and max retriggers. SDK Runtime #213 verifies retrigger event and spin-state parity. |
| 24 | No award after the third retrigger. | Current code blocks awards after 3; verify no fourth event is emitted. |
| 25 | Multiplier continues from preserved value after retrigger. | Implemented with Q15 in Python and SDK adapter; multiplier and connection progression remain unchanged across all bonus-mode retriggers. |
| 26 | Simultaneous connections settle lowest to highest base payout. | SDK settlement and cap clipping share one canonical base-payout ordering key. A fixed-fixture test verifies Python tracker and SDK per-connection clipped payouts match. Full generated-book parity remains pending. |
| 27 | Equal base-payout tie: Symbol ID ascending. | Current code uses symbol strings/IDs; verify exact identifier ordering in fixtures. |
| 28 | Tie-break by smallest grid index, then lexicographical position list. | Canonical 0-based row-major index is row × 7 + column. Python and SDK sort positions in this order; deterministic SDK regression coverage passes. Full generated-book parity remains pending. |
| 29 | 7×7 cascade, simultaneous removal, gravity/refill, repeat until no win or cap. | Fixed-board test now executes the pinned SDK's real tumble_board and compares the resulting 7×7 grid to Python cascade output; winInfo/updateTumbleWin/tumbleBoard payload assertions pass. Full seeded-book parity remains pending. |
| 30 | Separate weighted outcome distributions for each paid mode. | Supported by separate mode books/LUTs. Final mode-specific weights remain unverified. |
| 31 | Automatic RTP optimization. | Supported by Math SDK optimizer, which adjusts LUT outcome weights after book generation. |
| 32 | Hybrid Genetic Algorithm then Bayesian/local refinement. | Not a documented SDK-native pipeline. Official pinned optimizer is the Rust evolutionary/Gaussian-distribution outcome-weight optimizer. No Bayesian stage exists in current repo. |
| 33 | Only six paying-symbol weights may change. | This is an owner constraint for any separate reel-strip calibration. It is not the Stake optimizer control: native optimization reweights pre-generated outcome rows in the LUT. Any reel change requires new books before LUT optimization. |
| 34 | Full constrained search, no arbitrary narrow bounds. | Can be expressed with optimizer trial parameters, RTP fences, scaling and mean/median constraints; bounds must still be explicit and valid. |
| 35 | Optimize six paying-symbol weights; Wild/Scatter fixed. | Separate reel-strip calibration requirement, not a native LUT optimizer setting. Current strips encode WILD=3 and SCATTER=2 stops per reel. |
| 36 | Positive probabilities, total distribution normalized to 100%. | BR0/FR0 each have 95 stops per reel: A10, K12, Q14, J16, MASK18, RAVEN20, WILD3, SCATTER2. Each symbol probability is its stop count divided by 95; each reel distribution sums to 100%. These are provisional, not calibrated. |
| 37 | Optimize RTP accuracy, balanced win frequency and controlled volatility. | SDK supports RTP/hit-rate/average-win fences, payout-range scaling, mean-to-median bounds and simulated-player ranking. Current game_optimization.py uses score_type=rtp and broad shared M2M bounds, not mode-specific volatility. |
| 38 | Different volatility profiles per mode. | Supported through per-mode optimizer parameters; requires numeric targets. |
| 39 | Base Game Low volatility. | Qualitative only. Convert to measured mean/median and distribution constraints; pinned verifier also requires Base standard deviation ≥0.6. |
| 40 | Regular Bonus Buy Medium volatility. | Qualitative only. Convert to numeric constraints and pass all verifier risk checks. |
| 41 | Super FS Very High volatility. | Qualitative only; still must pass standard deviation, CVaR, tail-liability and big-win-frequency risk checks. |
| 42 | At 50,000×, stop gameplay, show Max Win celebration and end. | Math SDK can stop further game logic at cap. Celebration is frontend-only; no further payout/gameplay. |
| 43 | Celebration waits until Continue. | Frontend interaction. Keep RGS round active until playback/celebration finishes, then call end-round. |
| 44 | Final summary, then return to Base Game. | Frontend/RGS sequencing; not implemented in current visual demo. |
| 45 | Summary shows total payout and final multiplier only. | Compatible with clear final-win display. Full rules/paytable still need to be available in game info. |
| 46 | Preserve last-used bet after Max Win. | UI preference, not math. Clamp to current RGS bet limits/levels. |
| 47 | Restore last-used bet after reload. | Authenticate returns defaultBetLevel and allowed bet levels, not a guaranteed last-used bet. Persist as frontend preference and revalidate. |
| 48 | Lock bet during active bonus. | Consistent with one active RGS round per session; another play is rejected until round completion. Disable bet/mode controls during playback. |
| 49 | Resume exact saved state after disconnect. | Supported as playback recovery, not live game-state continuation. RGS returns unfinished precomputed round and last recorded round.event. |
| 50 | Save every state-changing event. | Use /bet/event playback checkpoints. Event marker is non-empty, max 32 bytes, stored only while round active. Do not persist an independent RNG/game-state machine. |
| 51 | Official Stake Engine RNG exclusively in production. | Correct distinction: RGS makes production weighted outcome selection; Math SDK Python RNG is for offline book generation. |
| 52 | SDK-native outcome generation. | Supported. Use pinned Math SDK hooks to create complete rounds; RGS selects completed outcomes from published LUT/books. |
| 53 | Complete outcome validation plus independent Python/SDK verification. | Strong project gate. Current fixed/seeded board tests are partial; full generated-book/event parity pending. |
| 54 | Preserve mismatch evidence and block certification. | Sound internal release policy; retain seed, sim ID, board, expected/actual payout/events and logs. |
| 55 | Full CI/release gate including math, parity, RTP, review, security, reproducible build and integrity. | Stronger than published minimum; not all gates pass yet. |
| 56 | Full semantic versioning, immutable tags, changelog, hashes, rollback and channels. | Internal governance; release tags/artifacts not yet complete. |
| 57 | Direct commits to active development branch. | Owner preference. Use only feat/violent-night-clean-stake-package; never merge main or touch exporterwar/exporters-war-room. |
| 58 | Commit after every meaningful task. | Owner workflow preference; small descriptive commits after relevant tests. |
| 59 | Stop, investigate, fix and rerun after CI failure. | Owner workflow preference; do not build dependent work on failed gates. |
| 60 | 95% overall and 100% critical-logic coverage. | Internal target, not Stake requirement. Measure on VIOLENT NIGHT-owned code; exclude third-party SDK. |
| 61 | Full regression, edge-case, historical-bug and affected-mode simulation suite. | Appropriate project gate; current tests do not prove full book/event parity. |
| 62 | Full reproducibility/audit package. | Capture commit, config, reel/paytable weights, sim counts/seeds, Python/SDK/Rust versions, optimizer params, reports, hashes and rerun instructions. |
| 63 | Expand search, independently validate, block certification and report failure if target remains unreachable. | Consistent with hard project target. Do not relax RTP or mechanics silently. |

## 3. Repository discrepancies

1. Q15/Q23: implemented in Python, canonical SDK adapter, force-trigger mapping, frontend retrigger guidance and both owner ruleset copies. Regression tests and latest CI pass; full generated-book/event parity is still pending.
2. Q5: 10M paid rounds per mode are now configured in run.py, but not executed because the SDK parity gate remains closed.
3. Q26/Q28: SDK cap clipping uses the same connection-order helper as multiplier settlement. Python/SDK fixed-fixture cap allocation and row-major tie-break tests pass in SDK Runtime #213; full generated-book parity remains required.
5. Q32–Q36: native optimizer reweights outcome rows. It does not optimize symbol probabilities. Symbol/reel calibration must be a separate stage.
6. Q37–Q41: current optimizer settings are shared (min_m2m 0.01, max_m2m 50.0, score_type rtp); they do not implement Low/Medium/Very High mode profiles.
7. Reel-strip diagnostics: owner-approved provisional counts remain A10, K12, Q14, J16, MASK18, RAVEN20, WILD3, SCATTER2 (95 stops per reel). The uniform and GA/local experiments were non-publishing reel-sensitivity diagnostics only; they did not run Stake's weighted-LUT optimizer and must not be interpreted as RTP feasibility results. The expanded search Actions #5 failed because an extreme candidate could not construct a valid BR0 reel within 20,000 attempts. This is a candidate-generation constraint failure, not proof that 96.5% RTP is unreachable. Stop using symbol-weight search as the primary RTP-calibration path.
8. Paytable and reel strips remain provisional. Q33's fixed-paytable constraint does not mean current paytable is final/approved.
9. Q43–Q50: current client is a visual demo, not full Web SDK/RGS integration. Celebration, summary, bet preference, active-round lock and reconnect playback remain pending.
10. Q53/Q55/Q60–Q62: SDK Runtime #213 passes 47 tests, including fixed-fixture Python/SDK parity for cluster positions, real tumble board, winInfo/updateTumbleWin/tumbleBoard payloads, multiplier events, cap allocation and retrigger state/events. Full generated-book event parity, coverage targets, complete security review and reproducibility manifest remain pending.
11. Publishing: SDK_RULES_PARITY_VERIFIED remains False. Do not generate or upload final books/LUT/index before parity and weighted-LUT feasibility pass.

## 4. Pinned SDK verifier checks

Pinned Math SDK utils/rgs_verification.py contains:
- Submission RTP range 0.960–0.967, rounded to four decimals for checking.
- At least one 1× base mode.
- Maximum mode cost 50,000×.
- Maximum payout 1,000,000×.
- Base standard deviation minimum 0.6.
- Additional risk checks for top win, cost multiplier, standard deviation, worst 0.1% CVaR, tail liability and big-win frequencies.

The documented optimizer supports per-mode RTP/hit-rate/average-win conditions, mutually exclusive condition ordering, payout-range scaling, mean-to-median volatility bounds and simulated-player ranking. The optimization paper describes an evolutionary process over discrete payout distributions; it does not document Bayesian refinement.

## 5. Validation snapshot

Project status files report:
- Python Math Engine Tests: Actions #171, 89 tests, PASS (commit a9e661761b3bf4b4bd609071f2d7126d525ddc60).
- Pinned SDK Runtime: Actions #213, 47 tests, PASS (commit 2ef9b8bac6545033aadcbe576161572857662b26). Includes actual Base/Bonus Buy/Super Free Spins SDK round smoke checks.
- Math Simulation Validation: Actions #144, Base (10,000 rounds), Bonus Buy (2,500 rounds) and Super FS (2,500 rounds) diagnostic jobs all PASS (commit a9e661761b3bf4b4bd609071f2d7126d525ddc60).
- Diagnostic #144 samples: Base 10,000, Bonus Buy 2,500, Super FS 2,500. Raw observed RTP: 5,205.712%, 5,365.022%, 2,917.764%. These are unweighted raw-reel Monte Carlo diagnostics, not exact weighted-LUT RTP or certification. The values indicate severe over-return and block RTP sign-off.
- Uniform candidate pilot Actions #1 completed successfully; candidate artifacts report 15 stops each for A/K/Q/J/MASK/RAVEN and fixed WILD3/SCATTER2. Raw RTP remains 20.4×/36.5×/19.2× for Base/Bonus Buy/Super Free Spins respectively, not 0.965× target.
- Six-symbol GA/local feasibility search Actions #2 completed: 12 unique candidates evaluated (8 population, 2 generations); best uniform weights yielded screening RTP 1,946.28% / 2,798.73% / 1,601.96% for Base / Bonus Buy / Super Free Spins. This is not exhaustive proof, but all sampled candidates remain far above target.
- Targeted local refinement Actions #3 completed with 20 candidates. Best observed per-mode RTPs were Base 1,946.28%, Bonus Buy 2,085.83%, Super Free Spins 1,206.12%; all materially above the 96.5% target. Candidate reels were in-memory only and canonical strips unchanged.
- Expanded reel-sensitivity search Actions #5 failed on an extreme candidate: no valid BR0 reel could be constructed after 20,000 attempts. No canonical reel file was changed; this is not a weighted-LUT optimizer result.
- Math Engine Tests #181 passed: 99 tests in 1.785s. Math Simulation Validation #154 is still running.
- The earlier 20-candidate sample is not sufficient to declare the target unreachable; continue broad search and then independently validate the strongest candidates.
- Structural constraint: 93 of 95 stops (97.8947%) are paying symbols or Wild substitutes; only 2 of 95 are non-paying Scatters. Wild/Scatter are fixed by Q35, so this may materially constrain hit-rate reduction.
- Stake docs confirm RGS selects a pre-generated simulation ID with probability proportional to its LUT weight. The exact mode RTP is the weighted expectation `sum(weight × payout) / sum(weight) / mode_cost`; each published LUT payout must match its book `payoutMultiplier` exactly.
- With owner-approved mode costs, 96.5% RTP means expected payout 0.965× base bet for Base (cost 1×), 48.25× base bet for Regular Bonus Buy (cost 50×), and 96.5× base bet for Super Free Spins (cost 100×). These are long-run expected values, not per-spin payout promises.
- Official docs warn that when the unweighted simulated distribution is far above target, optimizer weighting can create poor presentation patterns (e.g. visually promising boards that do not connect). Therefore first verify the raw distribution and mode-specific fences, then run the pinned SDK optimizer; do not force wins or change mechanics to make every spin pay.
- `game_optimization.py` hit-rate semantics were checked against the pinned Rust SDK source (`optimization_program/src/main.rs`): numeric `hr` values are reciprocal odds ("1 in X"), and the optimizer converts each to probability with `1 / hr`. The prior numeric values 53.4759 and 2.4349 therefore used the correct representation for the older 1.87%/41.07% pilot. Updated the provisional values to match the latest 10k Base diagnostic: 209 Natural Bonuses / 10,000 rounds = 2.09%, encoded as `hr=1/0.0209`; zero-return frequency `1-0.5927=40.73%`, encoded as `hr=1/0.4073`. Wincap reciprocal odds derive as `average_win/(RTP*mode_cost)`; Basegame remains the single `hr="x"` remainder fence. Added local validation for positive reciprocal odds and total implied probability ≤1. Recalculate these pilot rates from final generated SDK books/force files before optimizer execution.
- Weighted-LUT RTP verification: pending; no production books/LUTs generated.
- Latest implementation validation: Math Engine Tests #171 PASS (89 tests); SDK Runtime #213 PASS (47 tests); Math Simulation Validation #144 PASS (10,000 Base rounds and 2,500 rounds per paid-feature mode). Diagnostic RTP is far above 96.5%; no 10M-per-mode run has been started.
- Fixed-fixture event parity: PASS for winInfo, updateTumbleWin, tumbleBoard, updateGlobalMult and freeSpinRetrigger checks in SDK Runtime #213. Full generated-book/event parity: pending.
- Full Web SDK app and RGS staging: pending.
- Studio upload/acceptance: not done.

The Q15/Q23 integration and 10M-per-mode configuration are committed; an intermediate missing-colon syntax error and stale SDK expectations were fixed. Latest Math, Simulation and SDK Runtime workflows passed. These checks do not close weighted-LUT or full event-parity gates.

## 6. Integration order

1. Official docs/SDK pins are frozen; owner rules, Python/SDK logic and retrigger handler guidance are updated for Q15/Q23.
2. Q5 10M paid-round counts are configured for all three modes, but the parity gate prevents execution.
3. Q15/Q23 regression tests pass in Python and SDK CI; SDK Runtime #213 also verifies fixed-fixture event parity.
4. Fixed-fixture Python↔SDK parity now covers cluster positions, real tumble/refill, Scatter identity, connection ordering, cap allocation, multiplier events and retrigger events. Next: extend to seeded full-round book/event parity across Base, Bonus Buy and Super Free Spins.
5. Run a constrained six-paying-symbol weight feasibility search with WILD/SCATTER fixed and paytable/mechanics unchanged; report whether 96.5% can be reached. Do not modify canonical reels until a candidate is reviewed.
6. If symbol-weight feasibility is demonstrated, define numeric per-mode volatility constraints for Low/Medium/Very High while satisfying all SDK/Studio risk checks.
7. Set all three simulation counts to 10M per mode only after full parity and calibration feasibility; run non-publishing diagnostics.
8. Run pinned SDK optimizer only after full SDK parity, valid 10M-per-mode books and criterion-level frequency analysis. Independently verify exact weighted RTP, integer LUT weights, quotas, uint64 totals and book/LUT payout hashes.
8. Build full Web SDK frontend; implement RGS wallet flow, playback checkpoints, reconnect, bet preferences, Max Win celebration and summary.
9. Validate staging wallet settlement, mode costs, >2× bet confirmation, replay and reconnect.
10. Only after every gate passes, generate final publish package, record immutable hashes/version metadata and request Studio review.

Implementation is proceeding in gated commits. Do not generate final books/LUTs or publish until full parity, optimizer feasibility and exact weighted-RTP verification pass.

## 7. Optimizer-parameter audit — 2026-12-11

Pinned Math SDK source was checked at `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d`, specifically `optimization_program/optimization_config.py` and `utils/rgs_verification.py`. Official documentation was cross-checked against the optimizer setup contract.

| Parameter | SDK meaning / audit | VIOLENT NIGHT decision |
|---|---|---|
| `num_show` | Number of candidate distributions retained/shown to the optimizer pipeline (serialized as `num_show_pigs`). | Current 1,000 is provisional; benchmark after valid books exist. |
| `num_per_fence` | Candidate distributions generated per fence (serialized as `num_pigs_per_fence`). | Current 5,000 is provisional; do not increase blindly before measuring runtime/memory. |
| `min_m2m`, `max_m2m` | Bounds on mean-to-median ratio used while breeding candidate fence distributions. | Shared 0.01–50.0 is not a meaningful Low/Medium/Very High profile. Replace only after valid mode distributions and measured ratios exist. |
| `pmb_rtp` | Player-bank threshold used by simulated-player scoring: a trial succeeds when accumulated payout / (spins × bet) reaches this threshold. | Current 1.0 is a break-even-style scoring threshold, not the mode RTP target. Keep provisional until the scoring objective is explicitly approved. |
| `sim_trials` | Number of simulated player trials used in candidate ranking. | Current 5,000 is provisional; validate precision/runtime before finalizing. |
| `test_spins`, `test_weights` | Spin horizons and their score weights; the weights should form a deliberate ranking objective. | Current [100, 500, 1,000] and [0.2, 0.3, 0.5] are template-derived, not approved product requirements. |
| `score_type` | Passed through as optimizer scoring configuration. | Current `rtp` is not yet justified against the intended player-experience objective; inspect pinned Rust scoring branch and validate before changing. |
| `max_trial_dist` | SDK default is 15 when omitted by the constructor. | Not overridden in VIOLENT NIGHT; retain SDK default unless benchmark evidence supports a change. |

### Separate Studio/RGS risk gates

The pinned verifier has independent submission and risk checks; optimizer mean-to-median bounds do not replace them. The source currently defines:
- Submission RTP: 0.960–0.967 per mode; base mode cost exactly 1×; maximum mode cost 50,000×; maximum win 1,000,000×; Base standard deviation minimum 0.6.
- Risk checks: top win, mode cost, standard deviation, worst 0.1% CVaR (relative and absolute), tail liability (40× cost and 10,000×), and frequencies at 5,000×, 10,000×, 25,000×, 50,000× and 100,000×.

### Decision / gate

- Do not assign arbitrary numerical Low/Medium/Very High M2M bands from qualitative labels alone.
- The current shared `_parameters()` values remain explicitly provisional; no optimizer run is authorized by this audit.
- After full parity and valid diagnostic books, calculate each mode's actual mean, median, M2M, standard deviation, CVaR, tail-liability and big-win frequencies. Then propose separate per-mode M2M bands and simulated-player score settings, and run the pinned verifier independently.
- Keep `SDK_RULES_PARITY_VERIFIED=False`. No book/LUT/index generation, Studio upload or certification is authorized.


## 8. Pinned optimizer score-path verification — 2026-12-11

Source inspected at `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d`:
- `optimization_program/src/setup.rs` declares `score_type: String` in `SetupConfig`.
- `optimization_program/src/main.rs` deserializes the setup TOML, but does not pass `config.score_type` into `run_farm` or any scoring function.
- Repository-wide pinned-source search found no optimizer use of `score_type` beyond its declaration and template/config serialization.
- The active candidate-ranking path in `create_show_pigs` calls `run_simulation`. That function samples candidate outcomes using `WeightedIndex`, evaluates each configured test-spin horizon, counts the fraction of trials whose cumulative return divided by total wager is at least `pmb_rtp`, then combines those success fractions using `test_spins_weights`.
- Therefore `score_type="rtp"` is a serialized/template field but is **not an active score selector** in this pinned Rust optimizer path. It must not be described as an RTP-accuracy objective or used to justify a calibration claim.
- `pmb_rtp=1.0` is the simulated-player break-even return threshold. It is distinct from the game-mode RTP target (96.5%).

### Decision

- Keep `score_type` documented as inert/ignored by the pinned Rust execution path; do not build product decisions around it.
- If this SDK revision is used, candidate selection is the weighted simulated-player success score described above. The team must explicitly approve whether that objective is appropriate before any official optimizer run.
- Do not change `pmb_rtp`, test horizons or their weights without a measured rationale and approval.
- No optimizer was run and no production math was generated during this source audit.


## 9. Current parity-suite coverage audit — 2026-12-11

Reviewed `stake-upload/math-sdk/games/violent_night/tests/test_python_sdk_parity.py` at branch head. The file currently contains eight test methods:
1. Full SDK paytable tiers against Python rules.
2. Bonus connection order and multiplier progression.
3. Wild assignment and cluster payouts.
4. 250 seeded random 7×7 boards for cluster positions and payouts (seed 20261210).
5. Connection multiplier event trace.
6. Simultaneous connection cap allocation.
7. One deterministic real-SDK tumble/refill board and Scatter trace.
8. Retrigger event and free-spin state.

This is useful fixture and component parity coverage, but it is **not full generated-round parity**:
- The 250 seeded random boards validate cluster evaluation, not the SDK's full random spin lifecycle.
- The real SDK tumble test uses a controlled initial board and prescribed refill symbols.
- The retrigger test calls the SDK state handler with a constructed state; it does not enter and complete a full naturally generated bonus round.
- The suite does not yet compare a large set of seeded SDK-native complete outcomes against Python outcomes, including RNG-selected initial boards, all cascades, feature entry, FS/retrigger lifecycle, complete event payloads, and final payout/cap.

### Required next parity work

1. Build a deterministic SDK-native outcome harness using the pinned SDK RNG/outcome entry points, with fixed seeds or injected deterministic symbol draws.
2. For each test outcome, capture initial board, every cascade board, winning clusters, payout ordering, multiplier events, Scatter identity/count, feature entry, FS/retrigger transitions, final payout and cap.
3. Replay the same symbol draws through the Python reference engine and compare normalized state/event traces.
4. Include edge fixtures for simultaneous clusters, Wild single-use assignment, Scatter persistence/refill identity, 3+ FS retrigger and 4+ Base entry, max-three retriggers, multiplier 512× cap, and 50,000× round cap.
5. Run the complete parity suite in CI and retain deterministic failing seeds/traces as artifacts.

Until these checks pass, `SDK_RULES_PARITY_VERIFIED=False` must remain unchanged. No production books/LUTs/index or Studio upload.


### Implemented seeded SDK-round replay check

Added `test_sdk_native_seeded_paid_rounds_replay_against_python_reference` to the parity suite. It calls the actual pinned-SDK `GameState.run_spin(sim, simulation_seed)` entry point for deterministic Base, Regular Bonus Buy and Super Free Spins samples. It then replays the exact reveal/tumble boards emitted by the SDK through the Python evaluator and compares:
- Every winning cluster's symbol, size, normalized positions and settled payout.
- Per-connection multiplier assignments and emitted `updateGlobalMult` sequence.
- Board-level win totals and the final book payout.
- Bonus entry/retrigger event thresholds, awarded-spin totals and the pinned SDK's pre-increment `updateFreeSpin` event counter semantics.

The first run exposed a test expectation error: the pinned SDK emits `updateFreeSpin.amount` before incrementing its internal counter, so the first event is 0. The assertion was corrected to match the actual pinned SDK lifecycle; no production game logic was changed for this correction.

CI run #222 on commit `46493be0a199fcecca81e83ab66ec8f9ba725bd9` completed successfully: **49 tests passed**.

### Remaining limitations

- Current generated-round replay is a deterministic smoke sample (five Base seeds, one Bonus Buy seed, one Super Free Spins seed), not a 10M-round parity proof.
- The Python replay consumes the SDK-emitted boards and refill events. It validates evaluation, settlement and lifecycle parity for those outcomes; it does not independently prove RNG stream equivalence or the distribution of SDK-generated outcomes.
- Expand the deterministic seed corpus, explicitly ensure a Natural Bonus Base round is covered, and retain per-seed traces before changing `SDK_RULES_PARITY_VERIFIED`.
- Production books/LUTs/index and Studio upload remain blocked.


### Natural Bonus generated-round coverage — CI run #223

The deterministic Base corpus now stops only after a genuine naturally generated Base round enters Natural Bonus; each attempted Base outcome is replayed against Python. The two paid feature modes are also exercised through SDK-native `run_spin`. Pinned SDK Runtime Compatibility run #223 for commit `4fb2430bfaf4418d7f332f0962f3049fbc0cc199` passed: **49 tests passed** (including the Natural Bonus search/replay, Bonus Buy and Super Free Spins replay checks).

This is stronger lifecycle smoke coverage, but it is still not RNG distribution parity, a full 10M-round comparison, or a release/certification gate. Keep `SDK_RULES_PARITY_VERIFIED=False` until broader corpus coverage and independent outcome-distribution verification are complete.


### Expanded feature-mode replay corpus — CI run #224

Expanded the generated-round replay corpus from one to five deterministic seeds in each paid feature mode (Regular Bonus Buy and Super Free Spins), while retaining the bounded Base seed search that must find and replay a genuine Natural Bonus. Pinned SDK Runtime Compatibility run #224 for commit `289ce24b4953d49b01d0f03f71da4354000f468b` passed: **49 tests passed**.

The replay remains a targeted deterministic integration sample. It does not replace large-scale seeded outcome analysis, RNG distribution validation, complete generated-book parity, or independent RGS verification.


### SDK edge-case assertions — CI run #226

Added three pinned-SDK adapter tests:
- **512× multiplier ceiling:** twelve sequential SDK connection settlements verify progression `2,4,8,16,32,64,128,256,512,512,512,512`.
- **Retrigger ceiling:** invokes the actual SDK adapter retrigger handler four times with qualifying unique-Scatter state; exactly three +5 awards are emitted, for 25 total awarded spins including the initial ten.
- **50,000× round cap:** sends a full 7×7 RAVEN board through the actual SDK `get_clusters_update_wins()` calculation path with 49,999.9× already accumulated; verifies the last connection is clipped to 0.1× and cumulative running payout ends at exactly 50,000×.

Pinned SDK Runtime Compatibility run #226 for commit `b75e7e0f6f07d9c9bda81183cecd48ec315c6dd8` passed: **52 tests passed**.

These cap/multiplier/retrigger edge cases exercise actual SDK adapter methods and state, but the constructed edge fixtures are not naturally generated complete `run_spin` outcomes. The seeded full-round replay corpus remains a separate smoke sample. The Scatter object-identity test likewise exercises the SDK's real tumble and object tracking using a controlled deterministic board. No claim of full RNG-distribution parity is made.


### Scatter identity repeat-scan assertion — CI run #227

Strengthened the real pinned-SDK tumble fixture to scan the same active board twice before tumble and again after tumble. It verifies:
- The four initial Scatter objects remain counted as four after repeated scans (no double-counting).
- A newly refilled Scatter object increases the unique count to five.
- Re-scanning the post-tumble board leaves the count at five.

Pinned SDK Runtime Compatibility run #227 for commit `f40b2119ca743654375470d5bc604e73c0895fc7` passed: **52 tests passed**.

Current edge coverage therefore includes controlled real-SDK Scatter identity/tumble, actual adapter retrigger and multiplier limits, and actual SDK cluster-settlement cap clipping. It remains fixture-level validation for those edge cases; no full natural-RNG occurrence proof for 512× or the 50,000× cap is claimed.


### Max-win stop-event verification — CI run #228

Extended the 50,000× cap fixture through the pinned SDK's actual `emit_tumble_win_events()` path after the capped win is recorded. It now verifies the SDK sets `wincap_triggered=True` and emits the terminal `wincap` event, confirming the round-stop signal in addition to exact 50,000× clipping.

Pinned SDK Runtime Compatibility run #228 for commit `b139ba12fd6290e3b9cb7157c970f1011293d5d8` passed: **52 tests passed**.


### Q26–Q28 payout tie-break correction — CI run #231

A source-to-ruleset audit found that both the Python bonus settlement and Stake SDK adapter had an unintended secondary tie-break by symbol ID before positions. The adapter also compared row/reel coordinate pairs rather than the canonical row-major grid indices. This contradicted the owner-approved ruleset, which specifies: sort connections by base payout ascending, then compare each connection's sorted 0-based row-major cell indices `row * 7 + column` lexicographically. Symbol ID is not a tie-break field.

Corrected both implementations:
- Python `BonusConnectionTracker` now uses the centralized `connection_order_key`.
- SDK `connection_order_key` converts SDK reel/row coordinates to row-major indices and returns only `(base_payout, positions)`.
- The SDK's simultaneous cap-allocation path uses the same adapter key, so multiplier progression and cap allocation share one deterministic order.
- Python replay expectations use the same row-major ordering.
- Added explicit equal-payout tests where K occupies earlier row-major cells than A; K must receive the earlier multiplier despite its later symbol ID.

Pinned SDK Runtime Compatibility run #231 for commit `db2f1529578558035adcc2d1b110f97090638d90` passed: **54 tests passed**.

This closes the identified tie-break implementation discrepancy for the tested Python and SDK paths. It does not by itself establish complete round parity, 10M-round statistical validation, or production readiness.


### Equal-payout cap-allocation regression — CI run #232

Strengthened the simultaneous-cluster cap test so both clusters have the same base payout. K is placed on earlier row-major cells than A, while K has the lexically later symbol ID. With a 0.25× remaining cap and Bonus Buy progression starting at 1×, the expected allocation is K = 0.20× at 1×, then A = 0.05× clipped from its 2× connection. This verifies the canonical tie-break controls both multiplier assignment and partial cap allocation, not just the standalone sort key.

Pinned SDK Runtime Compatibility run #232 for commit `074c2effa7b9ea9c8c0045c39c16349e06502837` passed: **54 tests passed**.


### Full Free Spins lifecycle consumption/retrigger assertions — CI run #234

Extended the SDK-native paid-round replay audit to validate the complete award/consumption lifecycle:
- A freegame reveal cannot occur before the corresponding `freeSpinTrigger` event.
- The final award total must equal `10 + 5 × retrigger_count`.
- Each awarded Free Spin must be consumed exactly once: `updateFreeSpin` event count and freegame reveal count both equal the final awarded total.
- The SDK's pinned pre-increment `updateFreeSpin.amount` sequence must remain `0..total-1`.
- The reported Free Spin total may increase on retrigger, but must never decrease; the final update must report the final awarded total.
- Retriggers remain limited to three.

The first run (#233) correctly failed because its new assertion incorrectly required the FS total to remain constant even after a retrigger. The SDK-native corpus exposed this on multiple feature seeds, including Super Free Spins seed 89. The assertion was corrected to require a monotonic nondecreasing total and the final awarded total. This was a test expectation defect, not a production game-code change.

Pinned SDK Runtime Compatibility run #234 for commit `e4e6637a182c02bb502f6f4237f7d5cc2d5abbac` passed: **54 tests passed**.


### Expanded SDK-native seed corpus — CI run #235

Expanded generated paid-round replay coverage while retaining deterministic seeds:
- Base mode now replays sequential seeds from 1 through at most 500 and requires at least five naturally triggered Natural Bonus rounds; all attempted Base rounds are replayed against the Python reference.
- Bonus Buy now replays 25 fixed SDK seeds (17 through 113, step 4).
- Super Free Spins now replays 25 fixed SDK seeds (23 through 119, step 4).
- The same full event, cluster payout, multiplier, scatter threshold, retrigger, FS award/consumption, and final-book payout assertions apply.

Pinned SDK Runtime Compatibility run #235 for commit `66168b89d70789aacd01ce69f369b5847f18f190` passed: **54 tests passed** (1.721s test runtime).

This is a broader deterministic replay corpus, not RNG stream parity, a statistical distribution test, or the required 10M paid-round production simulation.


## 8. Max-win round-loop termination audit — 2026-12-11

Pinned SDK source review at `engineio/math-sdk@141b4e89065ac4400769709a919259a923430c4d` confirmed that `evaluate_wincap()` emits the `wincap` event and sets `wincap_triggered`, while the generic template loop alone does not guarantee the complete VIOLENT NIGHT lifecycle stops. The game-specific `gamestate.py` explicitly gates:
- Cascade continuation through `should_continue_cascades()` (`totalWin > 0` and not `wincap_triggered`).
- Base-to-Free-Spins entry through `should_start_freespins()` (cap must not have triggered, then both scatter and forced-entry checks must pass).
- The Free Spins loop through `fs < tot_fs` and not `wincap_triggered`.
- Retrigger handling after each FS only when the cap has not triggered.

Added two SDK lifecycle regression tests:
1. A Base round reaching cap does not call `run_freespin_from_base()`.
2. A Free Spin reaching cap stops before another reveal and does not issue a retrigger, while still closing the Free Spins sequence with `end_freespin()`.

Validation: Stake Engine SDK Runtime workflow #236 passed on commit `a905d3fc38ae36b0cfabd7ce89d34412f3c55791`. The job instantiated the pinned SDK, executed genuine Base / Bonus Buy / Super Free Spins smoke rounds, and ran all 56 tests successfully (1.756s). This closes the specific max-win loop-termination test gap; it does not close full generated-book event parity, weighted-LUT RTP, or production readiness.


## 9. Max-win forced-distribution retry correction — 2026-12-11

A deeper review of the pinned SDK `src/state/state.py::check_repeat()` found a lifecycle edge case not covered by the prior cascade/feature-entry checks. When a distribution required `force_freegame=True`, reaching the overall max-win cap prevented feature entry (correctly), but the generic SDK repeat check could then mark the same paid round for retry because `triggered_freegame` remained false. That could discard a capped result and draw another paid outcome for the same simulation.

Corrected `game_override.py::check_repeat()`:
- If `wincap_triggered` is true, the round is terminal and `repeat` is explicitly kept false.
- The SDK repeat counter and `check_current_repeat_count()` guard are still advanced exactly once.
- The normal SDK criteria and forced-feature retry logic remains unchanged for uncapped rounds.

Added regression test `test_sdk_check_repeat_does_not_reroll_after_max_win_cap`, asserting no criteria/forced-feature lookups occur and the repeat guard still runs.

Validation: Stake Engine SDK Runtime workflow #238 passed on commit `b3d5be24ffb9b038f711a605cd959563b540df9d`; genuine Base / Bonus Buy / Super Free Spins smoke rounds passed and all 57 tests passed in 2.263s. The earlier workflow #237 was superseded/cancelled by the newer commit and is not counted as a pass.

This closes the discovered max-win forced-distribution reroll defect. It does not certify final-board/event-sequence parity, weighted-LUT RTP, or production readiness.


## 10. Serialized event ordering and terminal-board parity — 2026-12-11

Expanded the SDK-native generated-round replay assertions for Base (including naturally triggered bonuses), Regular Bonus Buy and Super Free Spins:
- Every serialized event index must equal its zero-based position in the book event array.
- Exactly one `finalWin` event must exist and it must be the terminal event.
- Reconstruct the final visible 7×7 grid by replaying the last reveal and all `tumbleBoard` events, then compare it with the SDK's terminal in-memory board. SDK internal aliases `W` / `S` are normalized to display symbols `WILD` / `SCATTER` for this comparison.
- Every Free Spins reveal must be immediately preceded by its `updateFreeSpin` counter event.
- A triggered feature must emit exactly one `freeSpinEnd` before `finalWin`; a non-feature Base outcome must not emit `freeSpinEnd`.
- At most one `wincap` event is allowed, and no reveal, tumble, feature trigger/retrigger or Free Spin update may occur after it.

Validation: The first assertion run exposed only a test-harness symbol-alias normalization mismatch; no game logic was changed for that failure. After normalizing the SDK's internal symbol aliases, Stake Engine SDK Runtime workflow #240 passed on commit `9872b5114888ce50707821dc232dde70fab572b9`. All 57 tests passed in 1.498s, including actual Base / Bonus Buy / Super Free Spins smoke rounds and the expanded deterministic SDK-native replay corpus.

This adds terminal board and event-stream ordering evidence to the deterministic seed corpus. It is not a 10-million-round statistical audit, RNG-stream equivalence proof, weighted-LUT RTP verification, or production certification.


## 11. Expanded unweighted Monte Carlo diagnostic — Actions #158

Scaled the reproducible Math Simulation Validation workflow defaults to 100,000 Base rounds and 25,000 rounds for each feature purchase mode. This remains a non-publishing Python reference-engine diagnostic using the canonical provisional BR0/FR0 reel strips; it is not Stake's native SDK book generation or weighted-LUT selection.

Workflow #158 on commit `3bf351418e9a0367cf20170bfb1c77b98f3a0a16` completed successfully for all three jobs. The complete math unit suite passed in each job, and all three JSON diagnostic artifacts were uploaded.

| Mode | Paid rounds | Cost per round | Mean return / round | Unweighted raw RTP | 95% CI for raw RTP | Median return | P99 return | Max observed | Feature observations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Base | 100,000 | 1x | 54.023114x | 5,402.3114% | 5,095.2091–5,709.4137% | 0.5x | 2,098.321x | 11,643.2x | 2,123 Natural Bonuses; 33,600 FS played |
| Bonus Buy | 25,000 | 50x | 2,591.731268x | 5,183.462536% | 5,124.6132–5,242.3119% | 2,005.1x | 9,288.981x | 14,794.3x | 25,000 bonus rounds; 397,840 FS played |
| Super Free Spins | 25,000 | 100x | 2,894.799872x | 2,894.799872% | 2,864.4330–2,925.1667% | 2,352.5x | 9,805.032x | 14,739.4x | 25,000 bonus rounds; 398,895 FS played |

Additional observations:
- Base Natural Bonus frequency was 2.123% (2,123 / 100,000).
- Fraction of Base outcomes at or below the 0.965x target return was 68.43%.
- Fraction of Bonus Buy outcomes at or below its 48.25x target return was 7.52%.
- Fraction of Super Free Spins outcomes at or below its 96.5x target return was 7.672%.
- Observed max-win cap hits were zero in all three samples.
- Feature-mode hit frequency was 99.988% for Bonus Buy and 100% for Super Free Spins in these samples.

Interpretation: all three unweighted distributions remain dramatically above the 96.5% target. This is a material calibration/optimizer-feasibility risk, not proof that a valid weighted LUT is impossible. Stake's optimizer can reweight generated outcome rows, but the supported target and risk constraints must be demonstrated on native SDK books. Do not alter the approved gameplay rules, paytable or reels silently, and do not treat these unweighted results as production RTP.

The full 10,000,000 paid rounds per mode have NOT been run. No production books, LUTs or publishing artifacts were generated. `SDK_RULES_PARITY_VERIFIED` remains false and the publishing gate remains closed.
