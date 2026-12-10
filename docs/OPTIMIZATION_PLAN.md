# VIOLENT NIGHT — Weighted-book optimization plan

## Scope and authority

This plan covers only the pinned Stake Math SDK optimizer at `141b4e89065ac4400769709a919259a923430c4d`. The owner-approved game rules remain in `OWNER_APPROVED_RULESET.md`. This document does not authorize changing multiplier mechanics or opening the publishing gate.

## Current state

- `stake-upload/math-sdk/games/violent_night/game_optimization.py` intentionally raises `NotImplementedError`.
- `run.py` intentionally keeps `SDK_RULES_PARITY_VERIFIED = False`.
- No Math SDK outcome books, optimized LUTs, or publish `index.json` have been generated.
- Three Python diagnostic reports exist, but they are not SDK-generated book distributions.
- The SDK's pinned optimizer uses per-mode `conditions`, `scaling`, and `parameters`; `verify_optimization_input` requires a condition for every configured distribution criterion and requires condition RTP shares to sum to the bet mode RTP.
- The Rust optimizer searches outcome weights under per-fence targets and mean-to-median constraints. It is not a simple operation that multiplies every payout by one scalar.

## Pinned SDK facts confirmed from source

At the pinned Math SDK revision:

1. `games/template/game_optimization.py` constructs `ConstructConditions`, `ConstructScaling`, and `ConstructParameters`, then calls `verify_optimization_input`.
2. `ConstructConditions` accepts RTP, hit rate, average win and optional identity/search conditions. If RTP is omitted, hit rate and average win must be supplied.
3. `verify_optimization_input` checks that optimization mode names match configured bet modes, every distribution criterion has a corresponding condition, and the sum of condition RTP shares equals the mode RTP.
4. `ConstructParameters` contains `min_mean_to_median`, `max_mean_to_median`, `pmb_rtp`, `simulation_trials`, test spin counts/weights, search counts and score type.
5. The Rust optimizer computes mean-to-median as target average win divided by the median of its candidate weighted distribution. It rejects candidates outside the configured min/max interval.
6. The SDK template defaults (`min_m2m=4`, `max_m2m=8`, `pmb_rtp=1`, sample condition splits and sample search sizes) are example-game parameters only. Do not copy them into VIOLENT NIGHT.

## Diagnostic inputs currently available

The expanded Python diagnostic reports use provisional BR0/FR0 strips and paytable:

| Mode | Cost | Target return | Raw P50 | Target / P50 | Fraction at/below target |
|---|---:|---:|---:|---:|---:|
| Base | 1× | 0.965× | 0.45× | 2.1444 | 70.95% |
| Regular Bonus Buy | 50× | 48.25× | 737.625× | 0.0654 | 10.00% |
| Super Free Spins | 100× | 96.5× | 2,276.525× | 0.0424 | 7.92% |

These are whole-mode aggregate ratios only. They are **not** per-criterion optimizer settings. In Base mode, the SDK has four criteria (`wincap`, `freegame`, `0`, `basegame`); each requires its own target share and candidate distribution analysis. The forced-feature criteria and unconstrained Base criteria have different outcome populations. Do not infer all four RTP shares from the whole-mode report.

The feature modes have a single `freegame` criterion each. Their aggregate target/P50 ratios show why copying the template's 4–8 mean-to-median bounds would be inappropriate. However, the exact optimizer bounds must be selected only after inspecting SDK-generated candidate books and running the pinned optimizer in a non-publishing diagnostic workflow.

The fraction-at-or-below-target metric only proves that low-payout samples exist in the Python diagnostic sample. It does not prove the SDK can achieve the exact target under its integer LUT weights, fences, quotas, max-win cap, mean-to-median constraints, or book format.

## Required next steps

1. Complete and document Python-to-SDK parity for the full payout lifecycle: entry-board payout, connection ordering, per-connection multiplier progression, cross-spin carry, retrigger reset/carry, win-cap clipping, and mode-cost denominator.
2. Generate a clearly labelled **diagnostic-only** SDK book sample in a separate non-publishing workflow after parity checks. Do not write or upload production publish files.
3. Report the SDK-generated outcome distribution separately for each configured criterion, including count, min, quantiles, median, max, hit frequency, and cap frequency.
4. Derive target RTP shares for every criterion. For Base, all four criteria must be explicitly accounted for and their shares must sum to 0.965. For Bonus Buy and Super Free Spins, validate the single `freegame` criterion against the corresponding mode cost.
5. Choose per-mode mean-to-median bounds from actual criterion-level candidate distributions. Do not copy sample-game parameters.
6. Run the pinned Rust optimizer in a diagnostic-only workflow, review all candidate distributions, and verify weighted RTP, volatility, hit frequency, max win and integer LUT precision.
7. Compare the optimized LUT and books against the exact target, mode cost and official format checks.
8. Only after review and explicit parity sign-off may `game_optimization.py` be enabled and `SDK_RULES_PARITY_VERIFIED` changed. Keep Chaser excluded until its player-controlled stop is proven compatible with the static-book/RGS contract.

## Non-negotiable safeguards

- Never modify the owner-approved multiplier or retrigger rules to make the optimizer easier.
- Never copy the cluster sample's paytable, RTP split, hit rates, volatility bounds, quotas, or search settings.
- Never treat the Python Monte Carlo average as the final published RTP.
- Never open the production publishing gate merely because a diagnostic optimizer run completes.
- Never claim a mode is calibrated until the weighted book/LUT, mode-cost denominator, max-win cap and official verification all agree.
