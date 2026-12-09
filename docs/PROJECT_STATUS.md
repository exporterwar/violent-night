# Project Status and Game Specification

Last updated: 2026-12-10

This file separates owner-confirmed parameters from provisional implementation assumptions. A code value is not an approved product rule merely because it exists in the repository.

## 1. Confirmed parameters

| Item | Confirmed value |
|---|---|
| Game title | VIOLENT NIGHT |
| Grid | 7 columns × 7 rows (49 cells) |
| Pay mechanic | Cluster Pays |
| Target RTP | 96.5% (target only; achieved RTP unverified) |
| Maximum win | 50,000× (accounting denominator unresolved) |
| Bonus multiplier at entry | 2× (scope/progression unresolved) |
| Bonus Buy price | 100× base bet → 10 Free Spins |
| Bonus Chaser price | 4× base bet → 10 Free Spins |
| Natural Scatter trigger | 4 Scatters → 10 Free Spins |
| Free Spins retrigger | Every additional 3 Scatters → 5 extra Free Spins |
| Super Spin 1 starting multiplier | 32× |
| Super Spin 2 starting multiplier | 128× |
| Super Spin 1 price | 250× base bet |
| Super Spin 2 price | 1,000× base bet |
| Super Spin multiplier scope | Full 7×7 grid |
| Super Spin progression | After a winning connection, double for the next spin |
| Super Spin ceiling | 512×; subsequent winning spins remain at 512× |
| Super Spin continuation | Continue on a winning connection; stop on a no-win spin |
| Super Spin max win | Stop at 50,000× cumulative awarded winnings |

32×/128× are game multipliers, not purchase prices. Super Spin prices are 250×/1,000×.

## 2. Repository implementation status

- Python math engine includes grid/evaluation/cascade/bonus primitives and seeded diagnostic simulation.
- Super Spin 1/2 are simulated in Python against the current provisional board generator and cascade resolver. This is diagnostic logic, not final SDK-native book generation.
- Stake Engine adapter scaffold exists under `sdk/violent_night/`; it currently declares only Base and Bonus Buy modes.
- The SDK scaffold contains provisional paytable/reels, Scatter award mappings, forced quotas and feature hooks. These are not approved rules and are not publishable.
- The client is a visual demo using local randomness; it is not connected to RGS or book events.
- GitHub Actions includes math unit tests, long-running simulation validation, client build and pinned SDK compatibility workflows. Latest run status must be checked per commit; earlier passing tests do not certify later changes.
- SDK source pins: Math SDK `141b4e89065ac4400769709a919259a923430c4d`; Web SDK `1843d60cedb94b390e641b563f32ad64353bec5e`.
- No verified Studio upload or staging RGS test is recorded.

## 3. Unresolved owner decisions

See `docs/OPEN_DECISIONS.md`. In particular:
- Complete symbol inventory, weights and paytable.
- Minimum cluster and adjacency.
- Cascade/refill/evaluation sequence and simultaneous-win handling.
- Wild and Scatter behavior.
- Remaining Bonus/Super Bonus distinctions, multiplier progression and Free Spins state rules.
- Bonus Chaser entry/purchase UX and SDK paid-mode implementation.
- Scatter evaluation semantics (per board vs cascade, repeated awards, max Free Spins).
- Final SDK-native Super Spin board/cascade/display behavior.
- Per-mode RTP accounting and max-win denominator.
- Statistical acceptance targets and feature interaction rules.

## 4. Provisional implementation assumptions — not approved

Existing code includes proposed 5-symbol minimum/orthogonal cluster assumptions, symbol weights/paytable, Scatter mappings, Bonus Chaser collection/retrigger rules, Bonus multiplier growth and forced outcome quotas. These must remain labelled provisional until explicitly approved. Do not silently promote them to product rules or use their results as certified math.

## 5. Release gates

1. Resolve/explicitly defer all P0 decisions.
2. Align the SDK scaffold to approved mechanics and remove unsupported assumptions.
3. Pass unit tests and pinned SDK runtime/lifecycle tests.
4. Implement all paid modes in SDK-native book generation.
5. Optimize per-mode LUTs and verify book/LUT payout parity.
6. Validate RTP, hit rate, volatility, feature frequency and max-win probability separately.
7. Complete frontend book playback and reconnect.
8. Complete RGS staging tests and Studio format checks.
9. Complete `docs/RELEASE_CHECKLIST.md` and owner sign-off.

No production-ready, RTP-certified or publishable claim is made at this stage.
