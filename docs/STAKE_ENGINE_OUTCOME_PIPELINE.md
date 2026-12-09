# VIOLENT NIGHT — Stake Engine outcome pipeline

## Purpose

Move production math from the standalone Python diagnostic engine to the pinned Stake Engine Math SDK. The RGS selects a pre-generated published outcome using its lookup-table weight; the frontend replays the returned book events.

## Pinned upstream dependency

- Math SDK: https://github.com/engineio/math-sdk
- Inspected commit: `141b4e89065ac4400769709a919259a923430c4d`
- Closest reference: `games/0_0_cluster` (structure/event flow only; never copy its math)
- Web SDK inspected commit: `1843d60cedb94b390e641b563f32ad64353bec5e`

Do not silently follow upstream main. Update pins only after source review and compatibility checks.

## Production data flow

1. Implement approved rules and state transitions in SDK-native modules.
2. Generate complete books for every paid mode.
3. Optimize integer selection weights independently per mode.
4. Verify each LUT payout against its matching book payout.
5. Run official format checks and calculate weighted per-mode statistics.
6. Publish the required Studio package.
7. Render only the returned book events in the frontend.

## Required Studio format

- `index.json`: modes with name, cost, events and weights.
- LUT CSV: no header; rows contain simulation ID, weight and payout multiplier.
- Payout multiplier is in hundredths of base bet (100 = 1.00×).
- Compressed JSONL books contain round ID, events and payoutMultiplier.
- Mode RTP is weighted expected payout divided by that mode's cost. Do not multiply payouts by mode cost a second time.

## Approved mode parameters

| Mode | Paid cost | Starting multiplier | Current implementation status |
|---|---:|---:|---|
| Base | 1× | — | Python diagnostic exists; SDK scaffold provisional |
| Bonus Buy | 100× | 10 Free Spins | SDK scaffold exists; final entry/multiplier semantics unresolved |
| Bonus Chaser | 4× | 10 Free Spins | Not yet declared as an SDK paid mode |
| Super Spin 1 | 250× | 32× | Python board/cascade diagnostic exists; not in SDK bet modes |
| Super Spin 2 | 1,000× | 128× | Python board/cascade diagnostic exists; not in SDK bet modes |

Super Spin 1 and 2 apply the current multiplier across the full 7×7 grid, double after a winning connection, stop growing at 512×, continue at 512× while connections keep winning, and stop on a no-win spin or 50,000× cumulative awarded winnings. The Python diagnostic implements this rule against the current provisional board generator and cascade resolver. This is not a final SDK book implementation or an approved resolution of all cascade/display details.

## Newly owner-confirmed Bonus rules

- Natural trigger: 4 Scatters award 10 Free Spins.
- Bonus Buy: 100× base bet awards 10 Free Spins.
- Bonus Chaser: 4× base bet awards 10 Free Spins.
- During Free Spins, every additional group/event of 3 Scatters awards 5 extra Free Spins.
- The exact Scatter counting window (per board vs across cascades), repeated awards on one board, maximum Free Spins, bonus multiplier progression/scope, and Chaser purchase UX remain unresolved. These details must not be invented.

## Provisional implementation warning

The current SDK scaffold contains development-only assumptions, including placeholder reel strips, provisional paytable values, provisional scatter award mappings, a forced-distribution quota, and Bonus Chaser/retrigger hooks. Those values are not approved game rules and must not be used to claim balanced RTP, feature frequencies, or publishable outcomes. The scaffold currently declares only Base and Bonus Buy paid modes; Super Spin paid modes are not present in its SDK configuration.

The SDK runner currently requests Base and Bonus Buy diagnostic book-generation counts only. It does not generate Super Spin books. Do not infer otherwise from the Python simulation workflow.

## Calibration and rare-event policy

- Diagnostic targets: 10,000,000 Base rounds and 1,000,000 rounds per paid-feature mode.
- Product max-win target: 50,000×. Its denominator (base bet vs total paid mode debit) still requires owner approval.
- Previously discussed max-win probability target: 0.00001% per paid round (1 in 10,000,000); this is a target, not demonstrated probability.
- Monte Carlo samples are diagnostics, not proof of rare-event probability.
- In the final discrete package, calculate exact max-win probability from the weighted books for each mode.
- Calibrate each mode independently. Official Stake Engine acceptance band and exact current requirements must be rechecked before publishing.
- RTP, hit frequency, volatility, feature frequency and max-win probability are separate metrics.

## Current verified status

- Python rules engine, cascade resolver and seeded diagnostic simulations exist.
- GitHub Actions has historical passing Math Engine Test runs on earlier commits. Latest runs on current revisions were still queued at last inspection; the large simulation runs on older revisions remained in progress.
- SDK adapter files exist under `sdk/violent_night/`; this is a scaffold, not a completed SDK project.
- The compatibility workflow is configured to install the pinned SDK, instantiate config/state and smoke-test Base and Bonus Buy. Its latest result must be checked before claiming runtime success.
- No final per-mode LUT optimization, complete Super Spin SDK integration, Web SDK event playback, staging RGS lifecycle test or Studio upload has been evidenced.
- The client currently uses local demo randomness and is not connected to RGS or outcome books.

## Next gates

1. Obtain owner approval or explicit deferral for every P0 decision in `docs/OPEN_DECISIONS.md`.
2. Remove or quarantine provisional SDK assumptions until approved.
3. Complete SDK lifecycle tests and actual event-schema validation.
4. Implement all paid modes with approved costs and feature rules.
5. Calibrate distributions, generate books/LUTs, and run official format checks.
6. Map every emitted event to the pinned Web SDK and test full playback/reconnect.
7. Test RGS authentication, play, end-round, bet-mode costs and recovery in staging.
8. Complete `docs/RELEASE_CHECKLIST.md` and obtain owner sign-off.

No production-ready, RTP-certified, RGS-tested or Studio-uploaded claim is valid until its evidence is recorded.
