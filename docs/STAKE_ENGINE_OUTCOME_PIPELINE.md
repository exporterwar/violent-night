# VIOLENT NIGHT — Stake Engine outcome pipeline

## Purpose
Move production math from the standalone Monte Carlo diagnostic to the pinned Stake Engine Math SDK. The RGS selects a pre-generated published outcome using its lookup-table weight; the frontend replays the returned events.

## Pinned upstream dependency
- Repository: https://github.com/engineio/math-sdk
- Inspected commit: `141b4e89065ac4400769709a919259a923430c4d`
- Closest game reference: `games/0_0_cluster` (structure and event flow only; never copy its math)
- Target game ID: `violent_night` (subject to Studio naming constraints)

Do not silently follow upstream `main`. Update the pin only after reviewing source changes and rerunning compatibility checks.

## Production data flow
1. **Game rules/state:** implement cluster, cascade, bonus, Chaser, multiplier and cap rules in SDK-native game modules.
2. **Book generation:** generate complete round outcomes, event sequences and final payout multipliers for every paid mode.
3. **Lookup-table optimization:** assign integer selection weights to generated books. An outcome's probability is its weight divided by the mode's total weight.
4. **Format verification:** verify each LUT payout matches the corresponding book's `payoutMultiplier`; run SDK format checks and inspect per-mode statistics.
5. **Studio package:** publish `index.json`, lookup-table CSV and zStandard-compressed JSONL books per mode.
6. **Provably Fair:** platform entropy selects among published outcomes according to their weights. It does not create or repair the underlying payout distribution.

## Required Studio format
- `index.json`: `modes` array; each entry has `name`, `cost`, `events`, `weights`.
- LUT CSV: no header; each row is `simulation_id,weight,payout_multiplier`; unsigned base-10 integers. Payout multiplier is in hundredths of base bet (100 = 1.00x) and must match the book.
- Game logic: zStandard-compressed JSON Lines (`.jsonl.zst`); each round has at least `id`, `events`, `payoutMultiplier`.
- Mode RTP is weighted expected payout divided by that mode's `cost`. Do not multiply lookup-table payouts by mode cost a second time.

## Mode plan
| Mode | Paid cost | Product input | Status |
|---|---:|---|---|
| Base | 1x | 7x7 Cluster Pays, 50,000x cap | Rules/paytable/distribution provisional |
| Bonus Buy | 100x | Direct standard bonus entry | Feature details/distribution provisional |
| Super Spin 1 | TBD | 32x starting multiplier | Purchase cost/full mechanic unresolved |
| Super Spin 2 | TBD | 128x starting multiplier | Purchase cost/full mechanic unresolved |

Earlier 200x/500x Super Spin prices were temporary diagnostic inputs only. They are not product decisions. 32x/128x are starting multipliers, not purchase prices.

## Calibration policy
- Base diagnostic Monte Carlo: 10,000,000 paid rounds.
- Other paid-feature diagnostic modes: 1,000,000 rounds each by default.
- 50,000x max-win probability target: 0.00001% per paid round (1 in 10,000,000).
- These samples are diagnostics, not proof of the rare-event target.
- In the final discrete package, compute exact weighted max-win probability as the sum of weights of max-win books divided by total mode weight.
- Forced max-win books/quota are not evidence of natural max-win probability; their final selection weights must be calibrated.
- Calibrate each paid mode independently. Current official Stake Engine FAQ requires each mode RTP between 96.0% and 96.7%; the project's 96.5% target is not achieved until verified from final weighted LUTs.
- Treat RTP, hit frequency, volatility and rare-event probability as separate acceptance metrics.

## Current status and next implementation
- `math/src/violent_night` is a standalone rules engine/Monte Carlo diagnostic. It does not yet generate Stake Engine books, optimized LUTs or Studio publish files.
- Current Super Spin simulation is a multiplied base-board diagnostic, not the final Super Spin model.
- Added `sdk/violent_night/` with SDK-native config, 7x7 game-state adapter, cluster evaluation hooks, feature hooks, deterministic placeholder BR0/FR0 strips and runner scaffold.
- Compatibility CI now copies the adapter into the pinned SDK checkout and compiles the game source. This is a source-compatibility gate only; it does not yet prove game imports, lifecycle correctness or successful book generation.
- Next: complete SDK lifecycle parity tests, validate all event payloads and bonus-buy entry semantics, calibrate reel strips/paytable, then run SDK book generation, LUT optimization and official RGS format checks.
- No production-ready or Studio-upload claim until SDK-native game logic, per-mode distributions, book/LUT consistency, frontend event mapping and staging RGS lifecycle pass.

## Official references
- https://stake-engine.com/docs/math
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/source-files/outputs
- https://stake-engine.com/fair
- https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d
