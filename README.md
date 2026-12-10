# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Current status:** Owner-approved gameplay rules are consolidated in `docs/OWNER_APPROVED_RULESET.md`. The Natural/Regular Bonus first connection pays 1× in both the Python diagnostic engine and canonical Stake upload adapter. Automated unit tests and pinned SDK runtime validation are pending. The adapter remains incomplete; no final books/LUTs have been generated, RGS staging has not been tested, and no Studio upload has been performed.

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
| Bonus Chaser | 4× purchase; no symbol; remains active until player disables or 10,000× Chaser payout cap; fresh board and reset on re-entry |
| Overall max win | 50,000× base bet |
| Target RTP | 96.5%; target only, not certified |

See `docs/OWNER_APPROVED_RULESET.md` for full sequencing and settlement rules.

## Important technical blocker

Stake Engine publishes finite precomputed outcomes selected by RGS lookup-table weights. Bonus Chaser's approved player-controlled disable action changes the length and payout of the feature. Its representation in the pinned SDK/RGS static-book model has not been verified. Do not pretend this is a normal fixed book mode or implement payout settlement in the client.

## Engineering principles

1. Follow official Stake Engine docs and pinned SDK snapshots; do not invent interfaces or event schemas.
2. Python diagnostic math and SDK-native outcomes must have exact rules parity.
3. The frontend replays authoritative book events only.
4. Never copy sample-game paytables, reels, quotas or mechanics.
5. Do not claim RTP certification, rare-event probability, SDK compatibility, RGS staging, Studio acceptance or production readiness without reproducible evidence.

## Repository map

- `docs/OWNER_APPROVED_RULESET.md` — authoritative owner-approved game rules.
- `docs/PROJECT_STATUS.md` — implementation status and blockers.
- `docs/OPEN_DECISIONS.md` — remaining technical blockers, not gameplay questions.
- `docs/SDK_SOURCE_AUDIT.md` — pinned source audit.
- `docs/SDK_MAPPING.md` — SDK requirement-to-source/test mapping.
- `docs/STAKE_ENGINE_OUTCOME_PIPELINE.md` — required books, LUTs and publishing pipeline.
- `math/` — Python diagnostic engine and deterministic tests.
- `sdk/violent_night/` — Stake Engine adapter scaffold; not yet production-ready.
- `client/` — visual demo; not yet connected to RGS or authoritative book events.

## Current branch

`feat/violent-night-clean-stake-package`

All changes are confined to this repository. `exporterwar/exporters-war-room` is out of scope.

## Official references

- https://stake-engine.com/docs
- https://stake-engine.com/docs/math/math-file-format
- https://stake-engine.com/docs/math/quick-start
- https://stake-engine.com/docs/math/high-level-structure/game-structure
- https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d
- https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e
