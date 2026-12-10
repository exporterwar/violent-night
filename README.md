# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Current status: NOT PUBLISHABLE.** Owner-approved gameplay rules are consolidated in docs/OWNER_APPROVED_RULESET.md. The Python math suite passes 89 tests (Math Engine Tests #166). The pinned Stake Math SDK runtime passed #196 with 42 adapter/config/parity tests. Math Simulation Validation #139 passed all three diagnostic jobs. Q15 and Q23 are implemented: all bonus retriggers preserve multiplier progression, and 3+ unique Scatters award +5 FS (maximum three retriggers). The gated run.py configuration now assigns 10 million paid rounds to each of Base, Regular Bonus Buy and Super Free Spins; book generation remains blocked pending full parity. The visual Svelte/Vite client remains a demo, not a live SDK/RGS integration. Raw reel-simulation RTP is not final weighted-book RTP; the 96.5% target has not been verified by integer LUT weights. No production books/LUTs/index have been generated or uploaded. Full Web SDK/RGS staging and Studio validation remain pending.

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
| Free Spins retrigger | 3+ unique Scatters across a Free Spin and cascades → +5 FS; max 3 retriggers |
| Natural / Regular Bonus Buy multiplier | First connection pays 1×; second pays 2×; then doubles to 512×; carries through retriggers |
| Super Free Spins multiplier | Starts at 2×; first connection pays 2×; doubles to 512×; carries across retriggers |
| Bonus Chaser | Deferred to V2; excluded from V1 paid modes, math and frontend |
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
- Bonus Chaser is deferred to V2 and remains excluded from V1 SDK paid modes. Q28's canonical grid-index tie-break and full generated-book/event parity remain open.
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
