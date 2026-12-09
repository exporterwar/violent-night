# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Current status:** Phase 0 / specification and source verification. A Python diagnostic engine, provisional SDK adapter scaffold and visual demo exist. They are not final game math or production integration. No final SDK-native outcome books/LUTs, production frontend, RGS staging integration or Studio upload has been verified.

## Confirmed game parameters

| Parameter | Current decision |
|---|---:|
| Game title | VIOLENT NIGHT |
| Grid | 7 × 7 |
| Game mechanic | Cluster Pays |
| Target RTP | 96.5% (achieved RTP unverified) |
| Maximum win | 50,000× (accounting denominator unresolved) |
| Bonus entry multiplier | 2× (scope/progression unresolved) |
| Bonus Buy | 100× base bet → 10 Free Spins |
| Bonus Chaser | 4× base bet → 10 Free Spins |
| Natural Scatter trigger | 4 Scatters → 10 Free Spins |
| Free Spins retrigger | Each additional group/event of 3 Scatters → 5 extra Free Spins |
| Super Spin 1 | 250× base bet; starts at 32× full-grid multiplier |
| Super Spin 2 | 1,000× base bet; starts at 128× full-grid multiplier |
| Super Spin progression | A winning connection doubles the multiplier for the next spin, capped at 512× |
| Super Spin continuation | Continue while a spin has a winning connection; stop on a no-win spin |
| Super Spin max-win stop | Stop at 50,000× cumulative awarded winnings |

The 32×/128× values are game multipliers, not purchase prices. See `docs/PROJECT_STATUS.md` and `docs/OPEN_DECISIONS.md` for unresolved scope and accounting details.

## Engineering principles

1. Official Stake Engine documentation and exact SDK source snapshots are the technical authority.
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
- `docs/OPEN_DECISIONS.md` — owner decisions required before math acceptance.
- `docs/SDK_SOURCE_AUDIT.md` — verified documentation and source audit, including inspected SDK SHAs.
- `docs/SDK_MAPPING.md` — requirement-to-source/test mapping.
- `docs/SDK_IMPLEMENTATION_PLAN.md` — staged implementation plan.
- `docs/STAKE_ENGINE_OUTCOME_PIPELINE.md` — RGS weighted-outcome, book and LUT pipeline.
- `docs/PROJECT_STRUCTURE.md` — repository layout and implementation boundaries.
- `docs/WINDOWS_SETUP.md` — Windows 11 toolchain and commands.
- `docs/RELEASE_CHECKLIST.md` — math, frontend, RGS and publishing acceptance gates.

## Current phase and blockers

**Phase 0 — Specification and source verification.** The public Math SDK cluster sample and Web SDK cluster frontend have been inspected at pinned commit snapshots. The Python diagnostic engine and SDK scaffolding contain provisional assumptions and must not be treated as approved or publishable math.

Game-specific math implementation is blocked until the owner explicitly approves or defers all Priority 0 decisions in `docs/OPEN_DECISIONS.md`. Remaining decisions include symbol inventory/paytable, cluster minimum and adjacency, cascade/refill order, Wild behavior, Scatter counting semantics, bonus multiplier/state rules, paid-mode accounting and the 50,000× cap denominator.

## GitHub work queue

- [Issue #1](https://github.com/exporterwar/violent-night/issues/1) — owner approval of core game rules (P0 blocker).
- [Issue #2](https://github.com/exporterwar/violent-night/issues/2) — Math SDK foundation.
- [Issue #3](https://github.com/exporterwar/violent-night/issues/3) — Web SDK event mapping.
- [Issue #4](https://github.com/exporterwar/violent-night/issues/4) — Stake Engine RGS lifecycle and paid-mode integration.
- [Issue #5](https://github.com/exporterwar/violent-night/issues/5) — reproducible validation and release evidence.

## Official references

- [Stake Engine documentation](https://stake-engine.com/docs)
- [Math SDK](https://github.com/engineio/math-sdk)
- [Web SDK](https://github.com/engineio/web-sdk)
- [Math SDK inspected source snapshot](https://github.com/engineio/math-sdk/tree/141b4e89065ac4400769709a919259a923430c4d)
- [Web SDK inspected source snapshot](https://github.com/engineio/web-sdk/tree/1843d60cedb94b390e641b563f32ad64353bec5e)
