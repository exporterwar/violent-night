# VIOLENT NIGHT

A 7×7 Cluster Pays slot-game project targeting Stake Engine.

> **Project status:** Initial repository foundation. No game math, outcome book, frontend, or production integration has been implemented yet.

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

The Super Spin multipliers are intended as game/grid multipliers, not wager prices. The exact application and payout aggregation rules still require implementation-level validation against the Math SDK.

## Project principles

1. Treat the official Stake Engine documentation and SDK source as the technical authority.
2. Keep game math and outcome generation authoritative on the server-side math/RGS path; the frontend only presents supplied game events.
3. Do not invent undocumented SDK interfaces or assume sample-game math is reusable.
4. Keep confirmed decisions separate from proposals and unresolved questions.
5. Validate every bet mode independently through simulation, including RTP, volatility, hit frequency, feature frequency, max-win probability and the 50,000× cap.
6. Do not publish generated math assets until they pass the applicable Stake Engine validation and approval requirements.

## Repository map

- `docs/PROJECT_STATUS.md` — confirmed decisions, current status and open design questions.
- `docs/SDK_IMPLEMENTATION_PLAN.md` — staged plan for Math SDK, Web SDK and RGS integration.

## Current phase

**Phase 0 — Specification and SDK verification.** Finalize feature rules and verify the exact SDK contracts before implementing game logic. See the documents in `docs/`.

## Official references

- [Stake Engine documentation](https://stake-engine.com/docs)
- [Math SDK](https://github.com/engineio/math-sdk)
- [Web SDK](https://github.com/engineio/web-sdk)
