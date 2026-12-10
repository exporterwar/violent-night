# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Current status: NOT PUBLISHABLE.** Owner-approved gameplay rules are consolidated in docs/OWNER_APPROVED_RULESET.md. The Python math suite passes 86 tests. The canonical Stake Math SDK candidate passed pinned-runtime CI #187, including real Base, Bonus Buy and Super Free Spins rounds plus 39 SDK adapter/optimization-configuration/cross-parity tests, including max-win feature-entry protection, zero-fence Free Spin routing, multi-batch force-key persistence, RGS payout increment checks and 250 seeded-random-board cluster comparisons. Deterministic 10,000-round Base and 2,500-round-per-feature diagnostics are complete. Fixed-board and seeded-random Python/SDK tests verify cluster positions, Wild assignment, all paytable tiers and bonus multiplier progression. The visual Svelte/Vite client now builds successfully in Client Build #8, but remains a demo, not a live SDK/RGS integration. The raw reel-simulation RTP is not the final weighted-book RTP; the 96.5% target has not yet been verified by integer LUT weights. The provisional paytable now follows the pinned SDK/RGS 0.10× payout increment. A non-publishing Rust optimizer diagnostic is running; weighted-LUT verification is pending; no production books/LUTs/index have been committed or uploaded, the full Web SDK app is not built, and RGS/Studio validation remains pending.

## Approved gameplay parameters

| Parameter | Approved rule |
|---|---|
| Grid | 7×7 (49 cells) |
| Mechanic | Cluster Pays; minimum cluster 5; orthogonal adjacency |
| Symbols | A, K, Q, J, MASK, RAVEN, WILD, SCATTER (8 total) |
| Wild | Substitutes for six paying symbols; each Wild used in at most one winning cluster per evaluation |
| Cascades | Simultaneous wins removed, gravity/refill, repeat until no win; no arbitrary cap |
| Natural Bonus | 4+ unique Scatters across one Base spin and all cascades → 10 Free Spins |
| Regular Bonus Buy | 50× base bet → 10 Free Spins |
| Super Free Spins | 100× base bet → 10 Free Spins; starts at 2× |
| Free Spins retrigger | Exactly 3 or 4 unique Scatters across a Free Spin and cascades → +5 FS; max 3 retriggers |
| Natural / Regular Bonus Buy multiplier | First connection pays 1×; second pays 2×; then doubles to 512×; reset on retrigger |
| Super Free Spins multiplier | Starts at 2×; first connection pays 2×; doubles to 512×; carries across retriggers |
| Bonus Chaser | 4× purchase; no symbol; first connection activation-only; second pays 2×; player-controlled stop; 10,000× Chaser payout cap |
| Overall max win | 50,000× base bet |
| Target RTP | 96.5%; target only, not certified |

## Current math diagnostics

The BR0/FR0 candidate strips preserve the approved eight-symbol inventory and per-reel counts, with no circular same-symbol run longer than three and at least seven positions between Scatter stops. These are provisional calibration candidates.

Expanded seeded raw-reel diagnostics (unweighted Monte Carlo):
- Base: 10,000 rounds; observed 2,220.77% raw RTP; 187 Natural Bonus triggers.
- Regular Bonus Buy: 2,500 rounds; observed 2,343.88% raw RTP.
- Super Free Spins: 2,500 rounds; observed 2,839.78% raw RTP.

These figures are not final game RTP. The pinned SDK optimization configuration now declares per-mode 96.5% targets and passes structural validation, but the optimizer has not been run and no weighted LUT has been verified. See stake-upload/VALIDATION_STATUS.md.

## Important technical blockers

- Full Python-to-SDK and generated-book/event parity still needs deterministic verification.
- run.py remains deliberately gated by SDK_RULES_PARITY_VERIFIED = False.
- Bonus Chaser's player-controlled stop is not yet proven compatible with static precomputed books/RGS; it remains excluded from SDK paid modes.
- Full Web SDK app/event playback, provider bet-mode key, RGS staging/reconnect and Studio acceptance remain pending.

## Repository map

- docs/OWNER_APPROVED_RULESET.md — authoritative owner-approved rules.
- docs/PROJECT_STATUS.md — implementation status and blockers.
- docs/SDK_MAPPING.md — SDK requirement-to-source/test mapping.
- docs/STAKE_ENGINE_OUTCOME_PIPELINE.md — books, LUTs and publishing pipeline.
- docs/RELEASE_CHECKLIST.md — final release gates.
- math/ — Python diagnostic engine and deterministic tests.
- stake-upload/math-sdk/games/violent_night/ — canonical Stake SDK candidate.
- stake-upload/web-sdk/ — event contract and integration notes; not a complete app.
- stake-upload/VALIDATION_STATUS.md — exact CI evidence and remaining gates.
- client/ — visual demo only; not connected to RGS or authoritative book events.

## Current branch

feat/violent-night-clean-stake-package

Do not touch exporterwar/exporters-war-room or merge to main until all release gates pass.

## Official references

- https://stake-engine.com/docs
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d
- https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e
