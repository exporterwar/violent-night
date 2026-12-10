# VIOLENT NIGHT — Weighted-book optimization plan

## Scope and authority

This plan covers only the pinned Stake Math SDK optimizer at `141b4e89065ac4400769709a919259a923430c4d`. Owner-approved gameplay rules remain in `OWNER_APPROVED_RULESET.md`. The optimizer settings below are engineering candidates, not approved game mechanics or proof of final RTP.

## Current state

- `stake-upload/math-sdk/games/violent_night/game_optimization.py` now contains an initial per-mode target configuration.
- `stake-upload/math-sdk/games/violent_night/tests/test_optimization_config.py` validates mode coverage, RTP-share sums, probability-remainder fence ordering and mean-to-median bounds.
- SDK runtime compatibility run #181 passed after the zero-fence reel-routing, multi-batch force-key and RGS payout-increment corrections; its 39-test package suite includes fixed-board and 250 seeded-random-board Python/SDK parity tests.
- `run.py` remains gated by `SDK_RULES_PARITY_VERIFIED = False`.
- No Math SDK outcome books, optimized LUTs or publish `index.json` have been generated. No Rust optimizer run has been performed.

## Pinned SDK facts confirmed from source

At the pinned Math SDK revision:

1. `games/template/game_optimization.py` constructs `ConstructConditions`, `ConstructScaling`, and `ConstructParameters`, then calls `verify_optimization_input`.
2. `ConstructConditions` accepts RTP, hit rate, average win and optional identity/search conditions.
3. `verify_optimization_input` checks that optimization mode names match configured bet modes, every distribution criterion has a corresponding condition, and the sum of condition RTP shares equals the mode RTP.
4. `ConstructParameters` contains `min_mean_to_median`, `max_mean_to_median`, `pmb_rtp`, `simulation_trials`, test spin counts/weights, search counts and score type.
5. In the pinned Rust optimizer, a condition with `hr="x"` is treated as the remaining probability mass: the optimizer derives its hit rate from `1 / (1 - total_probability_so_far)`. It must therefore be the final remainder fence when a mode has multiple criteria. A single-criterion mode may use `hr="x"`.
6. The Rust optimizer checks `target average win / candidate median` against the configured mean-to-median interval. Template defaults (`min_m2m=4`, `max_m2m=8`) are example-game parameters and exclude the current feature-mode aggregate target/median ratios.

## Current candidate target splits

All shares below sum to the 96.5% mode target. The current 0.814 / 0.150 Base split is a provisional engineering allocation, not an owner-approved mechanic or proof of optimizer success. It replaces the earlier 0.933 / 0.031 split because that earlier basegame contribution implied an average payout below the minimum nonzero cluster award.

| Mode | Criterion | RTP share |
|---|---|---:|
| Base | wincap | 0.001 |
| Base | freegame | 0.814 |
| Base | 0 | 0.000 |
| Base | basegame | 0.150 |
| Regular Bonus Buy | freegame | 0.965 |
| Super Free Spins | freegame | 0.965 |

Base's current candidate fence-frequency inputs are derived from the 10,000-round diagnostic pilot:
- Natural Bonus frequency: 187 / 10,000 = 1.87%; `freegame.hr = 53.4759358`.
- Zero-return frequency: 4,107 / 10,000 = 41.07%; `0.hr = 2.4348673`.
- The `wincap` fence derives its very small frequency from the 50,000× fixed win and 0.001 RTP share.
- `basegame` is the final `hr="x"` remainder fence. With the current pilot frequencies, its probability mass is approximately 57.06%; the 0.150 RTP share implies an average return of approximately 0.263× per selected basegame fence outcome, above the minimum 0.20× nonzero cluster payout.
- These frequencies are a starting split, not a final probability model. The `basegame` candidate population is not guaranteed to be disjoint from Natural Bonus outcomes because its SDK distribution does not force or exclude Free Game. Criterion-level book reports must verify the actual populations before optimizer results are trusted.

The feature modes each have one `freegame` criterion, so `hr="x"` fills the full mode probability mass.

## Mean-to-median search bounds

The expanded Python diagnostics give these whole-mode aggregate target/median ratios:

| Mode | Target return | Raw P50 | Target / P50 |
|---|---:|---:|---:|
| Base | 0.965× | 0.45× | 2.1444 |
| Regular Bonus Buy | 48.25× | 737.625× | 0.0654 |
| Super Free Spins | 96.5× | 2,276.525× | 0.0424 |

The candidate optimizer range is currently `min_mean_to_median=0.01`, `max_mean_to_median=50.0` for all three modes. This deliberately broad pilot range does not exclude the observed aggregate ratios. It is not a final volatility target. The corrected configuration passed pinned SDK compatibility workflow #181, including the Base minimum-payout feasibility test. The pinned Rust optimizer diagnostic workflow has been added and is pending a completed non-publishing run; it does not authorize production generation. Final bounds must be selected from SDK-generated, criterion-level outcome distributions.

## Important correction made

The first optimizer candidate placed the zero fence before two `hr="x"` fences and used `hr="x"` for multiple Base criteria. The pinned Rust code treats `x` as the remaining probability mass, so this ordering could consume the remaining mass before later criteria were processed. The candidate was corrected to:
- explicitly rate the `freegame` and `0` fences;
- place `basegame` last as the single Base remainder fence;
- keep `hr="x"` only on the single-criterion Bonus Buy and Super Free Spins modes;
- lower the initial mean-to-median minimum to 0.01 so the feature-mode pilot ratios are not excluded.

The new tests assert this structure. Passing configuration tests do not prove that the Rust optimizer can find valid distributions.

## Required next steps

1. Keep Actions #181 as the current passing structural-validation baseline; do not interpret it as a successful Rust optimizer run.
2. Complete Python-to-SDK parity for entry-board payout, connection ordering, per-connection progression, cross-spin carry, retrigger reset/carry, cap clipping and mode-cost denominator.
3. Generate a clearly labelled diagnostic-only SDK book sample in a separate non-publishing workflow after parity checks. Do not write or upload production publish files.
4. Report SDK-generated candidate outcomes separately for every criterion: count, min, quantiles, median, max, hit frequency and cap frequency.
5. Verify Base's forced-feature, zero and basegame candidate populations; do not assume they are mutually exclusive.
6. Validate the candidate RTP shares and HRs against criterion-level outcome data. For Base, the four shares (0.001 + 0.814 + 0 + 0.150) must sum to 0.965; Bonus Buy and Super Free Spins each target 0.965 on their single `freegame` criterion.
7. Run the pinned Rust optimizer in a diagnostic-only workflow. Review candidate distributions and verify weighted RTP, volatility, hit frequency, max win, integer LUT precision and quotas.
8. Compare optimized LUTs and books against the exact target, mode cost and official format checks.
9. Only after review and explicit parity sign-off may `SDK_RULES_PARITY_VERIFIED` be changed. Keep Chaser excluded until its player-controlled stop is proven compatible with the static-book/RGS contract.

## Non-negotiable safeguards

- Never modify owner-approved multiplier or retrigger rules to make optimization easier.
- Never treat cluster-sample or template-derived paytable, RTP splits, hit rates, volatility bounds, quotas or search settings as validated VIOLENT NIGHT settings. Every retained placeholder must be justified against criterion-level diagnostics before optimizer execution.
- Never treat Python Monte Carlo averages or target-threshold fractions as final published RTP.
- Never open the production publishing gate merely because configuration tests or a diagnostic optimizer run complete.
- Never claim a mode is calibrated until the weighted book/LUT, mode-cost denominator, max-win cap and official verification all agree.
