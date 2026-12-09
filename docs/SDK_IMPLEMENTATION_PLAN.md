# Stake Engine SDK Implementation Plan

## Authority and pins

Owner-approved gameplay rules: `OWNER_APPROVED_RULESET.md`. Math SDK pin: `141b4e89065ac4400769709a919259a923430c4d`. Web SDK pin: `1843d60cedb94b390e641b563f32ad64353bec5e`.

## Verified publication model

Stake Engine precomputes outcomes. The Math SDK produces ordered books, per-mode LUTs and `index.json`; the RGS selects a book row by LUT weight; the frontend replays returned book events. Official format details: https://stake-engine.com/docs/math/math-file-format.

## Current implementation

- Python diagnostic rules and tests have been reconciled on `feat/approved-rules-reconciliation`.
- SDK adapter has Base, Regular Bonus Buy (50×) and Super Free Spins (100×) mode declarations, plus the template-named optimization entry point and game readme.
- Bonus Chaser (4×) is intentionally excluded from SDK paid modes pending a verified player-controlled stop mechanism.
- Reel strips still contain legacy `C` placeholders; paytable/reels/weights remain provisional.
- SDK scatter accumulation and connection-level multiplier payout are not yet equivalent to the Python rules.
- No final books/LUTs, Web SDK integration, RGS staging or Studio upload exist.

## Work stages

### Stage 1 — Complete SDK-native gameplay parity

- Rebuild reel strips from an approved symbol distribution; no legacy Chaser symbol.
- Implement per-spin unique Scatter accumulation across initial board and all cascades.
- Trigger Natural Bonus only after the full Base spin cascade chain; fixed 10 Free Spins for 4+ Scatters.
- Implement exact 3/4 Scatter retrigger, +5 spins, maximum 3 per Bonus round.
- Implement per-winning-connection multiplier progression and reset/carry behavior for each Bonus mode.
- Map all events to the pinned Web SDK contract.
- Resolve whether Chaser player stop can be represented by the precomputed outcome/RGS contract.

### Stage 2 — Math calibration and publication

- Calibrate each supported paid mode independently to the official RTP acceptance band.
- Generate all outcomes and optimize integer LUT weights.
- Verify every LUT payout against its corresponding book `payoutMultiplier`.
- Run official format/statistics checks; calculate exact max-win probability from final book weights.
- Do not use Monte Carlo alone to claim rare-event probability.

### Stage 3 — Frontend and RGS

- Replace local demo randomness with authoritative book playback.
- Map every event to pinned Web SDK event handlers.
- Test authenticate, play, end-round, wallet settlement, replay and reconnect in authorized staging.

### Stage 4 — Release

- Complete `docs/RELEASE_CHECKLIST.md`.
- Record exact SDK SHAs, CI runs, book/LUT hashes, per-mode stats and staging evidence.
- Submit to Studio only after every gate passes.

## Non-negotiable constraints

Never copy sample-game math or fabricate SDK APIs. Never claim RTP certification, SDK compatibility, RGS staging, Studio acceptance or production readiness without reproducible evidence.
