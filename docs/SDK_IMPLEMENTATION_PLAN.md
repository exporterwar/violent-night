# Stake Engine SDK Implementation Plan

## Authority and pins

Owner-approved gameplay rules: `OWNER_APPROVED_RULESET.md`. Math SDK pin: `141b4e89065ac4400769709a919259a923430c4d`. Web SDK pin: `1843d60cedb94b390e641b563f32ad64353bec5e`.

## Verified publication model

Stake Engine precomputes outcomes. The Math SDK produces ordered books, per-mode LUTs and `index.json`; the RGS selects a book row by LUT weight; the frontend replays returned book events. Official format details: https://stake-engine.com/docs/math/math-file-format.

## Current implementation

- Active working branch: `feat/violent-night-clean-stake-package`.
- Python diagnostic engine implements the owner-approved rules and has passing unit-test evidence recorded in `stake-upload/VALIDATION_STATUS.md`.
- Canonical SDK adapter: `stake-upload/math-sdk/games/violent_night/`.
- Pinned SDK runtime CI run #120 passed: real Base, Regular Bonus Buy and Super Free Spins rounds executed; adapter unit tests and required source/asset checks passed.
- SDK mode declarations currently contain Base (1×), Regular Bonus Buy (50×) and Super Free Spins (100×).
- Bonus Chaser (4×) is intentionally excluded pending a verified player-controlled stop mechanism.
- BR0/FR0 strips contain only the approved eight internal symbol codes; their distributions remain provisional and uncalibrated.
- SDK adapter implements cascade-wide unique Scatter tracking, Natural Bonus/retrigger timing, Wild single-use allocation, per-connection Free Spin multipliers and cap clipping. Full generated-book/event parity remains pending.
- No final books/LUTs, complete Web SDK integration, RGS staging or Studio upload exist. SDK `run.py` remains deliberately gated.

## Work stages

### Stage 1 — Complete SDK-native gameplay parity

- Complete deterministic diagnostic simulation reports and inspect per-mode results.
- Calibrate reel strips, symbol weights and paytable without copying sample-game math.
- Verify generated-book parity for unique Scatter accumulation, post-cascade Natural Bonus trigger, exact 3/4 retriggers and connection-level multipliers.
- Map all emitted events to the pinned Web SDK contract; verify event ordering, retrigger display and Super Free Spins multiplier carry-forward.
- Resolve whether Chaser player stop can be represented by the precomputed outcome/RGS contract.

### Stage 2 — Math calibration and publication

- Calibrate each supported paid mode independently to the official RTP acceptance band.
- Generate outcomes and optimize integer LUT weights only after parity is verified.
- Verify every LUT payout against its corresponding book `payoutMultiplier`.
- Run official format/statistics checks; calculate exact max-win behavior from final book weights.
- Do not use Monte Carlo alone to claim rare-event probability or RTP certification.

### Stage 3 — Frontend and RGS

- Build the complete Web SDK app from the pinned source; replace local demo randomness with authoritative book playback.
- Map every event to pinned Web SDK event handlers.
- Resolve the actual provider/Studio bet-mode key.
- Test authenticate, play, end-round, wallet settlement, replay, interrupted-round recovery and reconnect in authorized staging.

### Stage 4 — Release

- Complete `docs/RELEASE_CHECKLIST.md`.
- Record exact SDK SHAs, CI runs, book/LUT hashes, per-mode stats and staging evidence.
- Submit to Studio only after every gate passes.

## Non-negotiable constraints

Never copy sample-game math or fabricate SDK APIs. Never bypass the `run.py` generation gate while distributions are provisional. Never claim RTP certification, SDK compatibility, RGS staging, Studio acceptance or production readiness without reproducible evidence.
