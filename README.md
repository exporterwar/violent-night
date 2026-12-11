# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Current status: NOT PUBLISHABLE.** The owner-approved V1 rules are in `docs/OWNER_APPROVED_RULESET.md`. The exact paytable is recorded in `docs/OWNER_MATH_INPUTS.md`; the Python math, canonical SDK adapter and reel strips have not completed migration. The latest inspected Stake Engine runtime workflows (#245 and #247; #247 commit `9be875dd62faab35260e30a468561433d273ac32`) failed on the first Base Game round with `ValueError: Symbol 'W' is not registered`: the canonical reels still contain legacy WILD code. The 96.5% RTP remains a target, not a verified result. No final weighted LUT/books, production RGS integration, Studio upload or acceptance is claimed.

## Approved V1 gameplay parameters

| Parameter | Approved rule |
|---|---|
| Grid | 7×7 (49 cells) |
| Mechanic | Cluster Pays; minimum cluster 5; orthogonal adjacency only |
| Paying symbols | A, K, Q, J, MASK, RAVEN, SKULL |
| Feature symbol | SCATTER only; non-paying |
| WILD | Removed from V1; no substitution behavior |
| SKULL | Ordinary paying symbol; highest-paying, above RAVEN; exact approved tiers are recorded in `docs/OWNER_MATH_INPUTS.md`; reel weight remains uncalibrated |
| Cascades | Evaluate all qualifying clusters together; remove winning positions simultaneously; gravity/refill; repeat until no win |
| Natural Bonus | 4+ unique Scatters across one Base spin and its cascades → 10 Free Spins |
| Regular Bonus Buy | 50× base bet → 10 Free Spins |
| Super Free Spins | 100× base bet → 10 Free Spins; starts at 2× |
| Free Spins retrigger | 3+ unique Scatters across a Free Spin and its cascades → +5 Free Spins; maximum 3 retriggers |
| Natural / Regular multiplier | First winning connection pays 1×; second pays 2×; then doubles to 512×; carries through retriggers |
| Super Free Spins multiplier | Starts at 2×; first winning connection pays 2×; doubles to 512×; carries through retriggers |
| Bonus Chaser | Deferred to V2; excluded from V1 paid modes, math, frontend and publishing |
| Overall max win | 50,000× base bet |
| Target RTP | 96.5%; target only, not certified |

## Current blockers

1. **Symbol migration:** canonical BR0/FR0 strips still contain legacy `W` and do not contain SKULL. They are stale and must not be used for V1 math or publishing.
2. **Paytable and weights:** exact 77-entry paytable is owner-approved in `docs/OWNER_MATH_INPUTS.md`; preserve it exactly. BR0/FR0 symbol counts and reel weights remain pending. Do not copy the removed WILD weight.
3. **Runtime:** latest inspected SDK runtime failed before completing a real Base Game round; see `stake-upload/VALIDATION_STATUS.md`.
4. **Python↔SDK parity:** cluster ordering, cascade lifecycle, Scatter identity/counting, multiplier progression and event metadata require deterministic parity tests.
5. **RTP:** no accepted weighted LUT exists. Monte Carlo diagnostics are not proof of theoretical RTP. Each paid mode must independently meet the 96.5% target using final integer LUT weights.
6. **Frontend/RGS:** the Svelte/Vite client is a visual demo, not a complete pinned Web SDK/RGS integration. Wallet settlement, replay/reconnect and provider staging remain unverified.
7. **Publishing:** no final production books/LUTs/index have been generated or uploaded; Studio acceptance has not occurred.

## Repository map

- `docs/OWNER_APPROVED_RULESET.md` — authoritative owner-approved V1 gameplay rules.
- `docs/PROJECT_STATUS.md` — implementation status and blockers.
- `docs/OPEN_DECISIONS.md` — remaining technical blockers; product rules are locked.
- `docs/SDK_MAPPING.md` — SDK requirement-to-source/test mapping.
- `docs/STAKE_ENGINE_OUTCOME_PIPELINE.md` — books, LUTs and publishing pipeline.
- `docs/RELEASE_CHECKLIST.md` — release gates.
- `math/` — Python diagnostic engine and tests; current Wild-era implementation requires migration.
- `stake-upload/math-sdk/games/violent_night/` — canonical Stake SDK candidate; current symbol migration is incomplete.
- `stake-upload/web-sdk/` — event contract and integration notes; not a complete app.
- `stake-upload/VALIDATION_STATUS.md` — CI evidence and remaining gates.
- `client/` — visual demo only; not connected to RGS or authoritative book events.

## Working branch

`feat/violent-night-clean-stake-package`

Do not touch `exporterwar/exporters-war-room` or merge to `main` until all release gates pass.

## Pinned SDK source snapshots

- Math SDK: https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d
- Web SDK: https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e
- Stake Engine documentation: https://stake-engine.com/docs
