# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Current status:** Documentation and SDK source audit are in progress. No VIOLENT NIGHT math model, outcome book, frontend app, RGS integration or production build has been implemented or tested.

## Confirmed game parameters

| Parameter | Current decision |
|---|---:|
| Game title | VIOLENT NIGHT |
| Grid | 7 × 7 |
| Game mechanic | Cluster Pays |
| Target RTP | 96% |
| Maximum win | 50,000× |
| Bonus multiplier at feature entry | 2× |
| Bonus Buy price | 100× base bet |
| Super Spin 1 starting multiplier | 32× |
| Super Spin 2 starting multiplier | 128× |

The Super Spin multipliers are intended game/grid multipliers, not wager prices. Their exact application and payout aggregation rules remain undecided. Super Spin purchase prices are also undecided.

## Engineering principles

1. Official Stake Engine docs and exact SDK source snapshots are the technical authority.
2. Math outcomes and payouts are authoritative in the precomputed math/RGS path; the frontend only renders returned book events.
3. Do not invent SDK APIs or reuse sample-game balance/math.
4. Separate confirmed product decisions from proposals and unresolved questions.
5. Validate every paid mode independently, including RTP, volatility, hit/feature frequency, max-win probability and cap behavior.
6. Never claim tests, simulations, certification or production readiness without reproducible evidence.

## Repository map

- `AGENTS.md` — engineering agent rules and scope boundaries.
- `CODEX_HANDOFF.md` — task brief for a coding agent.
- `CONTRIBUTING.md` — contribution and change discipline.
- `docs/PROJECT_STATUS.md` — confirmed game decisions and current status.
- `docs/OPEN_DECISIONS.md` — owner decisions required before math implementation.
- `docs/SDK_SOURCE_AUDIT.md` — verified documentation and source audit, including inspected SDK SHAs.
- `docs/SDK_MAPPING.md` — requirement-to-source/test mapping.
- `docs/SDK_IMPLEMENTATION_PLAN.md` — staged implementation plan.
- `docs/PROJECT_STRUCTURE.md` — repository layout and implementation boundaries.
- `docs/WINDOWS_SETUP.md` — Windows 11 toolchain and commands.
- `docs/RELEASE_CHECKLIST.md` — math, frontend, RGS and publishing acceptance gates.

## Current phase

**Phase 0 — Specification and source verification.** The public Math SDK cluster sample and Web SDK cluster frontend have been inspected at pinned commit snapshots. Product rules remain incomplete, so final math implementation is blocked until owner decisions are approved.

## GitHub work queue

Track implementation through the repository's [open issues](https://github.com/exporterwar/violent-night/issues). The first blocking task is the owner decision register.

## Official references

- [Stake Engine documentation](https://stake-engine.com/docs)
- [Math SDK](https://github.com/engineio/math-sdk)
- [Web SDK](https://github.com/engineio/web-sdk)
- [Math SDK source snapshot](https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d)
- [Web SDK source snapshot](https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e)
