# Stake Engine SDK Implementation Plan

## Authority and pins

Owner-approved gameplay rules: OWNER_APPROVED_RULESET.md. Math SDK pin: 141b4e89065ac4400769709a919259a923430c4d. Web SDK pin: 1843d60cedb94b390e641b563f32ad64353bec5e.

## Verified publication model

Stake Engine precomputes outcomes. The Math SDK produces ordered books, per-mode LUTs and index.json; the RGS selects a book row by LUT weight; the frontend replays returned book events. Official format details: https://stake-engine.com/docs/math/math-file-format.

## Current implementation

- Active working branch: feat/violent-night-clean-stake-package.
- Python diagnostic engine implements the owner-approved rules; 85 math tests pass. Fixed-board Python/SDK cluster, Wild, paytable and multiplier progression parity tests pass.
- Canonical SDK candidate: stake-upload/math-sdk/games/violent_night/.
- Pinned SDK runtime CI #138 passed actual Base, Bonus Buy and Super Free Spins rounds plus 35 SDK adapter/optimization-config/cross-parity tests.
- BR0/FR0 candidate strips preserve per-reel symbol counts, limit circular same-symbol runs to three and space Scatter stops by at least seven positions.
- SDK mode declarations contain Base (1×), Regular Bonus Buy (50×) and Super Free Spins (100×). Chaser remains excluded pending player-stop/RGS proof.
- Expanded raw diagnostics completed: Base 10,000 rounds; Bonus Buy and Super Free Spins 2,500 each. Raw RTP values are unweighted and not final published RTP.
- game_optimization.py now declares per-mode 96.5% target conditions. verify_optimization_input passes in SDK CI.
- run.py contains the complete gated create-books, optimize, regenerate-configs and RGS-verification pipeline. SDK_RULES_PARITY_VERIFIED remains False.
- No final books/LUTs/index, complete Web SDK app, RGS staging or Studio upload exist.

## Work stages

### Stage 1 — Complete SDK-native gameplay parity

- Verify exact Python-to-SDK payout parity on fixed boards and deterministic seeds.
- Compare feature-entry board payout, cluster ordering, Wild assignment and Scatter identity.
- Verify Natural/Regular 1× progression, Super Free Spins 2× progression, regular retrigger reset and Super carry-forward.
- Verify cap clipping and stop-before-next-cascade behavior.
- Replay every emitted event through the pinned Web SDK contract.

### Stage 2 — Weighted-book optimization and publication

- Run the pinned SDK optimizer only after Stage 1 parity is evidenced.
- Validate integer LUT weights, per-mode RTP, quota compliance and mean/median constraints.
- Confirm every LUT payout multiplier equals the corresponding book payoutMultiplier.
- Generate index.json, LUT CSVs and JSONL/Zstandard books only after all checks pass.
- Record exact book/LUT hashes, optimizer output and per-mode statistics.
- Do not use raw Monte Carlo mean as a substitute for final weighted-book RTP.

### Stage 3 — Frontend and RGS

- Build the complete Web SDK app from the pinned source; replace local demo randomness with authoritative book playback.
- Map every emitted event to pinned Web SDK event handlers.
- Resolve the actual provider/Studio bet-mode key.
- Test authenticate, play, end-round, wallet settlement, replay, interrupted-round recovery and reconnect in authorized staging.

### Stage 4 — Release

- Complete docs/RELEASE_CHECKLIST.md.
- Record exact SDK SHAs, CI runs, book/LUT hashes, per-mode weighted stats and staging evidence.
- Submit to Studio only after every gate passes.

## Non-negotiable constraints

Never copy sample-game paytables, reels, weights, quotas or mechanics. Never invent SDK APIs or claim unrun tests. Never bypass the run.py parity gate while full parity and weighted-book feasibility are unverified. Never claim RTP certification, RGS staging, Studio acceptance or production readiness without reproducible evidence.
