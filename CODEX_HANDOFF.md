# Engineering Handoff — VIOLENT NIGHT

## Authority

- Owner-approved gameplay rules: docs/OWNER_APPROVED_RULESET.md.
- Project state and blockers: docs/PROJECT_STATUS.md.
- Validation evidence: stake-upload/VALIDATION_STATUS.md.
- Pinned Math SDK: 141b4e89065ac4400769709a919259a923430c4d.
- Pinned Web SDK: 1843d60cedb94b390e641b563f32ad64353bec5e.

Gameplay decisions are locked. Do not ask the owner to repeat them or reopen them as product questions. Record technical incompatibilities separately.

## Current branch and work

Repository: exporterwar/violent-night.
Working branch: feat/violent-night-clean-stake-package.
Do not touch exporterwar/exporters-war-room, main, or the separate approved-rules branches.

The Python diagnostic engine contains the approved 7×7 grid/cluster rules, Wild allocation, unlimited cascade resolution, unique Scatter accounting, Natural Bonus/retrigger state, per-connection multipliers, paid-mode entry and settlement, and Chaser diagnostic state. The Free Spin retrigger Scatter-persistence defect is fixed.

BR0/FR0 candidate strips now distribute symbols across each reel, preserve per-reel symbol counts, cap circular same-symbol runs at three and separate Scatter stops by at least seven positions. They remain provisional.

The canonical Stake SDK candidate is stake-upload/math-sdk/games/violent_night/. Pinned runtime CI #163 passed actual Base, Regular Bonus Buy and Super Free Spins rounds plus 35 SDK adapter/optimization-configuration/cross-parity tests. Python math tests #156 passed 85 tests. Expanded diagnostic workflow #129 passed Base 10,000 rounds and each feature mode 2,500 rounds.

## Approved multiplier distinction

- Natural/Regular Bonus: first winning connection pays 1×; second pays 2×; then doubles to 512×; regular retrigger resets to 1×.
- Super Free Spins: first winning connection pays 2×; multiplier carries across retriggers.
- Bonus Chaser: first winning connection is activation-only; second pays 2×; player-controlled stop; separate 10,000× payout cap.

## Raw diagnostics — not final RTP

The unweighted reel Monte Carlo reports 2,220.77% Base, 2,343.88% Regular Bonus Buy and 2,839.78% Super Free Spins. These are not final published RTPs. Sampled outcomes exist below the 96.5% target thresholds, so weighted-book feasibility is worth testing.

game_optimization.py now declares per-mode target conditions and passes the pinned SDK input validator. run.py now contains the create-books → optimize → regenerate-configs → RGS-verification pipeline. The optimizer has not been executed. SDK_RULES_PARITY_VERIFIED remains False; no books/LUTs/index have been generated.

## Critical blockers

1. Complete deterministic Python-to-SDK parity for entry-board payouts, connection ordering, multiplier carry/reset, retrigger lifecycle and cumulative cap.
2. Run the pinned optimizer in a controlled non-publishing validation; prove integer LUT weights and quotas achieve 96.5% per mode.
3. If weighting cannot achieve target, calibrate only provisional paytable/reels/weights; do not silently change approved gameplay rules.
4. Complete full Web SDK app build and generated-book event playback.
5. Confirm provider/Studio bet-mode key; complete authorized RGS wallet settlement, interrupted-round recovery and reconnect tests.
6. Resolve Bonus Chaser player-stop compatibility or keep it out of V1.
7. Complete Studio validation and owner sign-off.

Never generate production files or claim RTP certification, RGS compatibility, Studio acceptance or production readiness without reproducible evidence.
