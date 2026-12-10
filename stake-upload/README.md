# Stake Engine upload workspace

**Current state: NOT PUBLISHABLE.** The canonical Math SDK candidate at math-sdk/games/violent_night/ passed pinned SDK runtime CI #167. This included actual Base, Regular Bonus Buy and Super Free Spins rounds plus 35 SDK adapter/optimization-config/cross-parity tests. The Python math suite passes 85 tests. Fixed-board Python/SDK tests also verify cluster, Wild, paytable and multiplier progression parity. Expanded seeded raw diagnostics are complete, but raw Monte Carlo RTP is not the final weighted-book RTP. The 96.5% target has not yet been verified by the pinned optimizer.

## Workspace layout

- math-sdk/games/violent_night/ — canonical Stake Math SDK candidate.
- spec/OWNER_APPROVED_RULESET.md — owner-approved V1 gameplay rules.
- web-sdk/ — pinned Web SDK event contract and targeted retrigger-handler guidance; not a complete app.
- VALIDATION_STATUS.md — exact CI evidence and outstanding release gates.

## Optimization status

- game_optimization.py now declares target conditions for Base, Regular Bonus Buy and Super Free Spins.
- The pinned SDK verify_optimization_input validation passes.
- The Base target split is wincap 0.001 + freegame 0.814 + basegame 0.150 + zero 0.
- Bonus Buy and Super Free Spins each target 0.965 RTP in their freegame condition.
- The optimizer has not been executed; these are target inputs, not verified weighted results.
- run.py contains the complete gated pipeline: create books, optimize, regenerate configs and run RGS verification.
- SDK_RULES_PARITY_VERIFIED remains False. No publish books/LUTs/index have been generated.

## Publishing contract

The Math SDK must generate library/publish_files/index.json, one LUT CSV per published mode, and corresponding JSONL/Zstandard book files. Do not hand-author or fabricate generated outcomes. LUT payouts must match each book's payoutMultiplier exactly.

The frontend upload must be a complete production build with index.html at the root and relative assets. The current client/ demo uses local randomness/demo credits and is not an RGS frontend.

## Remaining blockers

- Full Python-to-SDK and generated-book/event parity is not yet proven.
- BR0/FR0, paytable and optimization targets remain provisional until weighted-book validation.
- No final index.json, LUTs or outcome books exist.
- Full Web SDK app build, typed event playback and reconnect handling are pending.
- Provider/Studio bet-mode key is not confirmed.
- Bonus Chaser's player-controlled stop contract remains unresolved and Chaser is excluded from SDK paid modes.
- No RGS staging, wallet settlement validation or Studio acceptance has been performed.

Pinned dependencies: Math SDK 141b4e89065ac4400769709a919259a923430c4d; Web SDK 1843d60cedb94b390e641b563f32ad64353bec5e.
