# Engineering Handoff — VIOLENT NIGHT

## Authority

- Owner-approved gameplay rules: `docs/OWNER_APPROVED_RULESET.md`.
- Project state and blockers: `docs/PROJECT_STATUS.md`.
- Validation evidence: `stake-upload/VALIDATION_STATUS.md`.
- Pinned Math SDK: `141b4e89065ac4400769709a919259a923430c4d`.
- Pinned Web SDK: `1843d60cedb94b390e641b563f32ad64353bec5e`.

Gameplay decisions are locked. Do not ask the owner to repeat them or reopen them as product questions. Record technical incompatibilities separately.

## Current branch and work

Repository: `exporterwar/violent-night`.
Working branch: `feat/violent-night-clean-stake-package`.
Do not touch `exporterwar/exporters-war-room`, `main`, or the separate approved-rules branches.

The Python diagnostic engine contains the approved 7×7 grid/cluster rules, Wild allocation, unlimited cascade resolution, unique Scatter accounting, Natural Bonus/retrigger state, per-connection multipliers, paid-mode entry and settlement, and Chaser diagnostic state.

The canonical Stake SDK candidate is `stake-upload/math-sdk/games/violent_night/`. Its pinned runtime CI passed in Actions #120: real Base, Regular Bonus Buy and Super Free Spins rounds executed, adapter tests passed, and required SDK entry points/assets were present.

Approved multiplier distinction:
- Natural/Regular Bonus: first winning connection pays 1×; second pays 2×; then doubles to 512×; regular retrigger resets to 1×.
- Super Free Spins: first winning connection pays 2×; multiplier carries across retriggers.
- Bonus Chaser: first winning connection is activation-only; second pays 2×; player-controlled stop; separate 10,000× payout cap.

## Critical blockers

1. Paytable, BR0/FR0 reels, symbol weights and SDK distribution quotas remain provisional and require per-mode calibration.
2. Complete reproducible diagnostic simulation reports and artifact upload are not verified.
3. Full generated-book parity and end-to-end Web SDK event playback/reconnect remain pending.
4. Bonus Chaser's player-controlled stop is not proven compatible with the pinned static precomputed-book/RGS model; keep it out of the SDK paid-mode list.
5. No final `index.json`, LUT CSVs or JSONL/Zstandard books have been generated. `run.py` intentionally remains gated by `SDK_RULES_PARITY_VERIFIED = False`.
6. Provider/Studio bet-mode key, RGS staging, interrupted-round recovery, wallet settlement and Studio upload remain unverified.

Historical Super Spin 1/2 diagnostic helpers are separate legacy modes. They are not aliases for the approved 100× Super Free Spins purchase and are not included in the current three-mode SDK upload configuration.

## Rules for continued work

- Work only in `exporterwar/violent-night` and continue on `feat/violent-night-clean-stake-package`.
- Follow `docs/OWNER_APPROVED_RULESET.md` and official Stake Engine docs.
- Do not copy sample-game paytable, reels, weights, RTP, quotas or mechanics.
- Do not invent SDK APIs or claim unrun tests.
- Keep outcome generation gated until math parity, calibration and event mapping have reproducible evidence.
- Run tests in CI and record exact workflow results. If a pinned SDK interface cannot be verified, stop and document it.
